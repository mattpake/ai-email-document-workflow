from app.adapters.storage.local_storage import LocalStorageAdapter
# from app.adapters.storage.azure_blob_storage import AzureBlobStorageAdapter


def get_storage_adapter():
    # Future switch:
    # return AzureBlobStorageAdapter()
    return LocalStorageAdapter()
