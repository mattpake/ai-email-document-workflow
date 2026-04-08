import json
import os

from fastapi import APIRouter
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

from app.adapters.ai import get_ai_adapter
from app.adapters.parser import get_parser_adapter
from app.core.db import SessionLocal
from app.services.audit_log_service import add_audit_log
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/workers", tags=["workers"])

MAX_RETRIES = 3


def _process_email_message(db, message_id: str):
    email = get_email_by_message_id(db, message_id)
    if not email:
        return {"status": "skipped", "reason": "email_not_found", "message_id": message_id}

    if not email.raw_file_location:
        raise ValueError("Missing raw_file_location")

    if email.raw_file_location.startswith("local://mock-storage/"):
        raise ValueError(f"Legacy mock-storage path not supported: {email.raw_file_location}")

    parser = get_parser_adapter()
    ai = get_ai_adapter()

    raw_extracted_text = parser.extract_text(email.raw_file_location)
    extracted_data = None

    if email.document_type == "invoice":
        extracted_data = ai.extract_invoice_fields(
            subject=email.subject,
            raw_text=raw_extracted_text,
        )

    validation = validate_extracted_data(extracted_data)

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

    add_audit_log(
        db,
        message_id,
        "worker_processing",
        "success",
        f"Worker processed queued item with routing_state={validation['routing_state']}",
    )

    return {
        "status": "processed",
        "message_id": message_id,
        "routing_state": validation["routing_state"],
    }


@router.post("/process-next")
def process_next_queued_item():
    fully_qualified_namespace = os.getenv("AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE")
    queue_name = os.getenv("AZURE_SERVICE_BUS_QUEUE_NAME")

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
                    email = get_email_by_message_id(db, message_id)
                    current_retry_count = (email.retry_count or 0) if email else 0
                    new_retry_count = current_retry_count + 1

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

                        return {
                            "message_id": message_id,
                            "queue_status": "dead_lettered",
                            "retry_count": new_retry_count,
                            "message": "Message moved to dead-letter queue after max retries",
                            "error": str(e),
                        }

                    receiver.abandon_message(message)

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
    fully_qualified_namespace = os.getenv("AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE")
    queue_name = os.getenv("AZURE_SERVICE_BUS_QUEUE_NAME")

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
                        email = get_email_by_message_id(db, message_id)
                        current_retry_count = (email.retry_count or 0) if email else 0
                        new_retry_count = current_retry_count + 1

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

                            dead_lettered.append(
                                {
                                    "message_id": message_id,
                                    "retry_count": new_retry_count,
                                    "error": str(e),
                                }
                            )
                        else:
                            receiver.abandon_message(message)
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
        "message": "Queue processing completed",
        "processed_count": len(processed),
        "retried_count": len(retried),
        "dead_lettered_count": len(dead_lettered),
        "skipped_count": len(skipped),
        "processed": processed,
        "retried": retried,
        "dead_lettered": dead_lettered,
        "skipped": skipped,
    }
