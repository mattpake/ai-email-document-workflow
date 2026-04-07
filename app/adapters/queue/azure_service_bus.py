import json
import os

from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage

from app.adapters.queue.base import QueueAdapter


class AzureServiceBusQueueAdapter(QueueAdapter):
    def __init__(self):
        fully_qualified_namespace = os.getenv("AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE")
        queue_name = os.getenv("AZURE_SERVICE_BUS_QUEUE_NAME")

        if not fully_qualified_namespace:
            raise ValueError("AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE is not set")

        if not queue_name:
            raise ValueError("AZURE_SERVICE_BUS_QUEUE_NAME is not set")

        self.queue_name = queue_name
        self.client = ServiceBusClient(
            fully_qualified_namespace=fully_qualified_namespace,
            credential=DefaultAzureCredential(),
        )

    def enqueue(self, message_id: str) -> dict:
        payload = {"message_id": message_id}

        with self.client:
            sender = self.client.get_queue_sender(queue_name=self.queue_name)
            with sender:
                sender.send_messages(
                    ServiceBusMessage(
                        body=json.dumps(payload),
                        content_type="application/json",
                        subject="document-processing",
                    )
                )

        return {
            "message_id": message_id,
            "queue_status": "queued",
            "message": "Document queued in Azure Service Bus",
        }

    def receive_one(self):
        with self.client:
            receiver = self.client.get_queue_receiver(
                queue_name=self.queue_name,
                max_wait_time=5,
            )
            with receiver:
                messages = receiver.receive_messages(max_message_count=1, max_wait_time=5)
                if not messages:
                    return None, None

                message = messages[0]
                payload = json.loads(str(message))
                return message, payload

    def complete(self, message):
        with self.client:
            receiver = self.client.get_queue_receiver(
                queue_name=self.queue_name,
                max_wait_time=5,
            )
            with receiver:
                receiver.complete_message(message)
