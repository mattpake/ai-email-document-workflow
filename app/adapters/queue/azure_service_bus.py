from app.adapters.queue.base import QueueAdapter


class AzureServiceBusQueueAdapter(QueueAdapter):
    def enqueue(self, message_id: str) -> dict:
        raise NotImplementedError(
            "AzureServiceBusQueueAdapter is a skeleton placeholder. "
            "Implement enqueue to Azure Service Bus here."
        )
