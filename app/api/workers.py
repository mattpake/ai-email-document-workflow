import json
import os

from fastapi import APIRouter
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

from app.core.db import SessionLocal
from app.services.email_store import get_email_by_message_id, update_email_by_message_id
from app.services.audit_log_service import add_audit_log
from app.adapters.parser import get_parser_adapter
from app.adapters.ai import get_ai_adapter
from app.services.validation_service import validate_extracted_data

router = APIRouter(prefix="/workers", tags=["workers"])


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
                email = get_email_by_message_id(db, message_id)
                if not email:
                    receiver.complete_message(message)
                    return {"message": f"Email {message_id} not found"}

                if not email.raw_file_location:
                    add_audit_log(
                        db,
                        message_id,
                        "worker_processing",
                        "failed",
                        "Missing raw_file_location",
                    )
                    receiver.complete_message(message)
                    return {"message": f"Email {message_id} has no raw_file_location"}

                if email.raw_file_location.startswith("local://mock-storage/"):
                    add_audit_log(
                        db,
                        message_id,
                        "worker_processing",
                        "failed",
                        f"Skipping legacy mock-storage message: {email.raw_file_location}",
                    )
                    receiver.complete_message(message)
                    return {
                        "message_id": message_id,
                        "message": "Skipped legacy mock-storage message"
                    }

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

                receiver.complete_message(message)

                return {
                    "message_id": message_id,
                    "queue_status": "processed",
                    "routing_state": validation["routing_state"],
                    "message": "Queued document processed successfully",
                }

            finally:
                db.close()
