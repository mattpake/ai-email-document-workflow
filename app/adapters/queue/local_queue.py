from app.adapters.queue.base import QueueAdapter


class LocalQueueAdapter(QueueAdapter):
    def enqueue(self, message_id: str) -> dict:
        return {
            "message_id": message_id,
            "queue_status": "queued",
            "message": "Document queued for processing",
        }
