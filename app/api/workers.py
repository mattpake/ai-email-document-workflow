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


def _process_email_message(db, message_id: str):
    email = get_email_by_message_id(db, message_id)
    if not email:
        return {"status": "skipped", "reason": "email_not_found", "message_id": message_id}

    if not email.raw_file_location:
        add_audit_log(
            db,
            message_id,
            "worker_processing",
            "failed",
            "Missing raw_file_location",
        )
        return {"status": "skipped", "reason": "missing_raw_file_location", "message_id": message_id}

    if email.raw_file_location.startswith("local://mock-storage/"):
        add_audit_log(
            db,
            message_id,
            "worker_processing",
            "failed",
            f"Skipping legacy mock-storage message: {email.raw_file_location}",
        )
        return {"status": "skipped", "reason": "legacy_mock_storage", "message_id": message_id}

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
    skipped = []
    failed = []

    with client:
        receiver = client.get_queue_receiver(queue_name=queue_name, max_wait_time=5)
        with receiver:
            while True:
                messages = receiver.receive_messages(max_message_count=1, max_wait_time=3)

                if not messages:
                    break

                message = messages[0]

                try:
                    payload = json.loads(str(message))
                    message_id = payload["message_id"]

                    db = SessionLocal()
                    try:
                        result = _process_email_message(db, message_id)
                    finally:
                        db.close()

                    receiver.complete_message(message)

                    if result["status"] == "processed":
                        processed.append(result)
                    else:
                        skipped.append(result)

                except Exception as e:
                    failed.append(
                        {
                            "message_id": locals().get("message_id"),
                            "error": str(e),
                        }
                    )

    return {
        "message": "Queue processing completed",
        "processed_count": len(processed),
        "skipped_count": len(skipped),
        "failed_count": len(failed),
        "processed": processed,
        "skipped": skipped,
        "failed": failed,
    }
