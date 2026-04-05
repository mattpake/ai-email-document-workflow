from app.adapters.queue.local_queue import LocalQueueAdapter


def get_queue_adapter():
    return LocalQueueAdapter()
