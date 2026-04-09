import json
import logging

from fastapi import APIRouter
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

from app.adapters.ai import get_ai_adapter
from app.adapters.parser import get_parser_adapter
from app.core.db import SessionLocal
from app.core.settings import get_settings
from app.core.telemetry import get_tracer
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/workers", tags=["workers"])

MAX_RETRIES = 3
tracer = get_tracer("ai-email-worker")
logger = logging.getLogger("ai-email-worker")


def _process_email_message(db, message_id: str):
    with tracer.start_as_current_span("worker.process_message") as span:
        span.set_attribute("message_id", message_id)

        email = get_email_by_message_id(db, message_id)
        if not email:
            logger.warning(
                "Email not found during worker processing",
                extra={
                    "message_id": message_id,
                    "step": "worker_processing",
                    "status": "skipped",
                },
            )
            span.set_attribute("worker.status", "skipped")
            span.set_attribute("worker.reason", "email_not_found")
            return {"status": "skipped", "reason": "email_not_found", "message_id": message_id}

        span.set_attribute("document_type", email.document_type or "unknown")

        logger.info(
            "Worker started processing message",
            extra={
                "message_id": message_id,
                "document_type": email.document_type,
                "queue_status": email.queue_status,
                "step": "worker_processing",
                "status": "started",
            },
        )

        if not email.raw_file_location:
            raise ValueError("Missing raw_file_location")

        if email.raw_file_location.startswith("local://mock-storage/"):
            raise ValueError(f"Legacy mock-storage path not supported: {email.raw_file_location}")

        parser = get_parser_adapter()
        ai = get_ai_adapter()

        raw_extracted_text = parser.extract_text(email.raw_file_location)
        extracted_data = None

        if email.document_type == "invoice":
            with tracer.start_as_current_span("worker.ai_extraction") as extraction_span:
                extraction_span.set_attribute("message_id", message_id)
                extraction_span.set_attribute("document_type", email.document_type)
                extraction_span.set_attribute("subject", email.subject)
                extracted_data = ai.extract_invoice_fields(
                    subject=email.subject,
                    raw_text=raw_extracted_text,
                )
                extraction_span.set_attribute("extraction.has_data", extracted_data is not None)

                if extracted_data:
                    extraction_span.set_attribute(
                        "extraction.review_recommendation",
                        str(extracted_data.get("review_recommendation")),
                    )
                    extraction_span.set_attribute(
                        "extraction.confidence_score",
                        float(extracted_data.get("confidence_score") or 0.0),
                    )

        with tracer.start_as_current_span("worker.validation") as validation_span:
            validation_span.set_attribute("message_id", message_id)
            validation = validate_extracted_data(extracted_data)
            validation_span.set_attribute("routing_state", validation["routing_state"])
            validation_span.set_attribute(
                "validation.is_valid",
                bool(validation["validation_result"]["is_valid"]),
            )
            validation_span.set_attribute(
                "validation.missing_fields_count",
                len(validation["validation_result"]["missing_fields"]),
            )

        logger.info(
            "Worker validation completed",
            extra={
                "message_id": message_id,
                "document_type": email.document_type,
                "routing_state": validation["routing_state"],
                "step": "validation",
                "status": "success",
            },
        )

        with tracer.start_as_current_span("worker.db_update") as db_span:
            db_span.set_attribute("message_id", message_id)
            db_span.set_attribute("routing_state", validation["routing_state"])

            update_email_by_message_id(
                db,
                message_id,
                {
                    "queue_status": "processed",
                    "processing_status": "processed",
                    "raw_extracted_text": raw_extracted_text,
                    "extracted_data": extracted_data,
                    "routing_state": validation["routing_state"],
                    "validation_result": validation["validation_result"],
                    "last_error": None,
                },
            )

        with tracer.start_as_current_span("worker.audit_log") as audit_span:
            audit_span.set_attribute("message_id", message_id)
            audit_span.set_attribute("routing_state", validation["routing_state"])

            add_audit_log(
                db,
                message_id,
                "worker_processing",
                "success",
                f"Worker processed queued item with routing_state={validation['routing_state']}",
            )

        logger.info(
            "Worker finished processing message",
            extra={
                "message_id": message_id,
                "document_type": email.document_type,
                "queue_status": "processed",
                "routing_state": validation["routing_state"],
                "step": "worker_processing",
                "status": "success",
            },
        )

        span.set_attribute("worker.status", "processed")
        span.set_attribute("routing_state", validation["routing_state"])

        return {
            "status": "processed",
            "message_id": message_id,
            "routing_state": validation["routing_state"],
        }


@router.post("/process-next")
def process_next_queued_item():
    settings = get_settings()
    fully_qualified_namespace = settings.azure_service_bus_fully_qualified_namespace
    queue_name = settings.azure_service_bus_queue_name

    if not fully_qualified_namespace or not queue_name:
        return {"message": "Azure Service Bus is not configured"}

    client = ServiceBusClient(
        fully_qualified_namespace=fully_qualified_namespace,
        credential=DefaultAzureCredential(),
    )

    with client:
        receiver = client.get_queue_receiver(queue_name=queue_name, max_wait_time=5)
        with receiver:
            messages = receiver.receive_messages(max_message_count=1, max_wait_time=5)

            if not messages:
                logger.info(
                    "No queued messages found",
                    extra={"step": "worker_processing", "status": "empty_queue"},
                )
                return {"message": "No queued messages found"}

            message = messages[0]
            payload = json.loads(str(message))
            message_id = payload["message_id"]

            db = SessionLocal()
            try:
                try:
                    result = _process_email_message(db, message_id)
                    receiver.complete_message(message)

                    if result["status"] == "processed":
                        return {
                            "message_id": result["message_id"],
                            "queue_status": "processed",
                            "routing_state": result["routing_state"],
                            "message": "Queued document processed successfully",
                        }

                    return result

                except Exception as e:
                    with tracer.start_as_current_span("worker.failure") as failure_span:
                        failure_span.set_attribute("message_id", message_id)
                        failure_span.record_exception(e)

                        email = get_email_by_message_id(db, message_id)
                        current_retry_count = (email.retry_count or 0) if email else 0
                        new_retry_count = current_retry_count + 1

                        failure_span.set_attribute("retry_count", new_retry_count)

                        if email:
                            update_email_by_message_id(
                                db,
                                message_id,
                                {
                                    "retry_count": new_retry_count,
                                    "last_error": str(e),
                                    "processing_status": "failed",
                                },
                            )

                        add_audit_log(
                            db,
                            message_id,
                            "worker_processing",
                            "failed",
                            f"Worker failed attempt={new_retry_count}: {str(e)}",
                        )

                        logger.error(
                            "Worker processing failed",
                            extra={
                                "message_id": message_id,
                                "retry_count": new_retry_count,
                                "step": "worker_processing",
                                "status": "failed",
                            },
                        )

                        if new_retry_count >= MAX_RETRIES:
                            if email:
                                update_email_by_message_id(
                                    db,
                                    message_id,
                                    {
                                        "queue_status": "dead_lettered",
                                        "routing_state": "needs_review",
                                        "review_required": True,
                                    },
                                )

                            receiver.dead_letter_message(
                                message,
                                reason="processing_failed",
                                error_description=str(e),
                            )

                            failure_span.set_attribute("queue_status", "dead_lettered")
                            return {
                                "message_id": message_id,
                                "queue_status": "dead_lettered",
                                "retry_count": new_retry_count,
                                "message": "Message moved to dead-letter queue after max retries",
                                "error": str(e),
                            }

                        receiver.abandon_message(message)
                        failure_span.set_attribute("queue_status", "retry_pending")

                        return {
                            "message_id": message_id,
                            "queue_status": "retry_pending",
                            "retry_count": new_retry_count,
                            "message": "Processing failed, message returned to queue for retry",
                            "error": str(e),
                        }

            finally:
                db.close()


@router.post("/process-all")
def process_all_queued_items():
    settings = get_settings()
    fully_qualified_namespace = settings.azure_service_bus_fully_qualified_namespace
    queue_name = settings.azure_service_bus_queue_name

    if not fully_qualified_namespace or not queue_name:
        return {"message": "Azure Service Bus is not configured"}

    client = ServiceBusClient(
        fully_qualified_namespace=fully_qualified_namespace,
        credential=DefaultAzureCredential(),
    )

    processed = []
    retried = []
    dead_lettered = []
    skipped = []

    with client:
        receiver = client.get_queue_receiver(queue_name=queue_name, max_wait_time=5)
        with receiver:
            while True:
                messages = receiver.receive_messages(max_message_count=1, max_wait_time=3)
                if not messages:
                    break

                message = messages[0]
                payload = json.loads(str(message))
                message_id = payload["message_id"]

                db = SessionLocal()
                try:
                    try:
                        result = _process_email_message(db, message_id)
                        receiver.complete_message(message)

                        if result["status"] == "processed":
                            processed.append(result)
                        else:
                            skipped.append(result)

                    except Exception as e:
                        with tracer.start_as_current_span("worker.failure") as failure_span:
                            failure_span.set_attribute("message_id", message_id)
                            failure_span.record_exception(e)

                            email = get_email_by_message_id(db, message_id)
                            current_retry_count = (email.retry_count or 0) if email else 0
                            new_retry_count = current_retry_count + 1

                            failure_span.set_attribute("retry_count", new_retry_count)

                            if email:
                                update_email_by_message_id(
                                    db,
                                    message_id,
                                    {
                                        "retry_count": new_retry_count,
                                        "last_error": str(e),
                                        "processing_status": "failed",
                                    },
                                )

                            add_audit_log(
                                db,
                                message_id,
                                "worker_processing",
                                "failed",
                                f"Worker failed attempt={new_retry_count}: {str(e)}",
                            )

                            logger.error(
                                "Worker batch processing failed",
                                extra={
                                    "message_id": message_id,
                                    "retry_count": new_retry_count,
                                    "step": "worker_processing",
                                    "status": "failed",
                                },
                            )

                            if new_retry_count >= MAX_RETRIES:
                                if email:
                                    update_email_by_message_id(
                                        db,
                                        message_id,
                                        {
                                            "queue_status": "dead_lettered",
                                            "routing_state": "needs_review",
                                            "review_required": True,
                                        },
                                    )

                                receiver.dead_letter_message(
                                    message,
                                    reason="processing_failed",
                                    error_description=str(e),
                                )

                                failure_span.set_attribute("queue_status", "dead_lettered")
                                dead_lettered.append(
                                    {
                                        "message_id": message_id,
                                        "retry_count": new_retry_count,
                                        "error": str(e),
                                    }
                                )
                            else:
                                receiver.abandon_message(message)
                                failure_span.set_attribute("queue_status", "retry_pending")
                                retried.append(
                                    {
                                        "message_id": message_id,
                                        "retry_count": new_retry_count,
                                        "error": str(e),
                                    }
                                )

                finally:
                    db.close()

    return {
        "processed": processed,
        "retried": retried,
        "dead_lettered": dead_lettered,
        "skipped": skipped,
    }
