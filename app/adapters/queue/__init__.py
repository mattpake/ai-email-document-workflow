from app.adapters.queue.azure_service_bus import AzureServiceBusQueueAdapter
# from app.adapters.queue.local_queue import LocalQueueAdapter


def get_queue_adapter():
    return AzureServiceBusQueueAdapter()
    # return LocalQueueAdapter()
