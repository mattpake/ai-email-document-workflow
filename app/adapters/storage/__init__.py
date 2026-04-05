from app.adapters.storage.local_storage import LocalStorageAdapter


def get_storage_adapter():
    return LocalStorageAdapter()
