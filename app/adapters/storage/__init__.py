from app.adapters.storage.azure_blob_storage import AzureBlobStorageAdapter
# from app.adapters.storage.local_storage import LocalStorageAdapter


def get_storage_adapter():
    return AzureBlobStorageAdapter()
    # return LocalStorageAdapter()
