import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    azure_storage_account_url: str | None
    azure_storage_container_name: str | None
    azure_service_bus_fully_qualified_namespace: str | None
    azure_service_bus_queue_name: str | None
    azure_document_intelligence_endpoint: str | None
    azure_openai_base_url: str | None
    azure_openai_model_deployment: str | None
    key_vault_name: str | None
    key_vault_url: str | None
    azure_openai_api_key: str | None
    azure_document_intelligence_key: str | None


@lru_cache
def _build_secret_client(vault_url: str):
    from azure.keyvault.secrets import SecretClient

    credential = DefaultAzureCredential()
    return SecretClient(vault_url=vault_url, credential=credential)


def _resolve_key_vault_url() -> str | None:
    key_vault_url = os.getenv("KEY_VAULT_URL")
    if key_vault_url:
        return key_vault_url

    key_vault_name = os.getenv("KEY_VAULT_NAME")
    if key_vault_name:
        return f"https://{key_vault_name}.vault.azure.net/"

    return None


def _resolve_secret(env_name: str, secret_name: str, key_vault_url: str | None) -> str | None:
    env_value = os.getenv(env_name)
    if env_value:
        return env_value

    if not key_vault_url:
        return None

    try:
        client = _build_secret_client(key_vault_url)
        return client.get_secret(secret_name).value
    except Exception:
        return None


@lru_cache
def get_settings() -> Settings:
    key_vault_url = _resolve_key_vault_url()

    return Settings(
        database_url=os.getenv("DATABASE_URL"),
        azure_storage_account_url=os.getenv("AZURE_STORAGE_ACCOUNT_URL"),
        azure_storage_container_name=os.getenv("AZURE_STORAGE_CONTAINER_NAME"),
        azure_service_bus_fully_qualified_namespace=os.getenv("AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE"),
        azure_service_bus_queue_name=os.getenv("AZURE_SERVICE_BUS_QUEUE_NAME"),
        azure_document_intelligence_endpoint=os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"),
        azure_openai_base_url=os.getenv("AZURE_OPENAI_BASE_URL"),
        azure_openai_model_deployment=os.getenv("AZURE_OPENAI_MODEL_DEPLOYMENT"),
        key_vault_name=os.getenv("KEY_VAULT_NAME"),
        key_vault_url=key_vault_url,
        azure_openai_api_key=_resolve_secret(
            env_name="AZURE_OPENAI_API_KEY",
            secret_name="azure-openai-api-key",
            key_vault_url=key_vault_url,
        ),
        azure_document_intelligence_key=_resolve_secret(
            env_name="AZURE_DOCUMENT_INTELLIGENCE_KEY",
            secret_name="azure-document-intelligence-key",
            key_vault_url=key_vault_url,
        ),
    )
