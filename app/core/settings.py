from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = Field(..., alias="DATABASE_URL")

    azure_storage_account_url: str = Field(..., alias="AZURE_STORAGE_ACCOUNT_URL")
    azure_storage_container_name: str = Field(..., alias="AZURE_STORAGE_CONTAINER_NAME")

    azure_service_bus_fully_qualified_namespace: str = Field(
        ..., alias="AZURE_SERVICE_BUS_FULLY_QUALIFIED_NAMESPACE"
    )
    azure_service_bus_queue_name: str = Field(..., alias="AZURE_SERVICE_BUS_QUEUE_NAME")

    azure_document_intelligence_endpoint: str = Field(
        ..., alias="AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"
    )
    azure_openai_base_url: str = Field(..., alias="AZURE_OPENAI_BASE_URL")
    azure_openai_model_deployment: str = Field(..., alias="AZURE_OPENAI_MODEL_DEPLOYMENT")

    key_vault_name: str = Field(..., alias="KEY_VAULT_NAME")

    applicationinsights_connection_string: Optional[str] = Field(
        default=None,
        alias="APPLICATIONINSIGHTS_CONNECTION_STRING",
    )

    azure_openai_api_key: Optional[str] = Field(default=None, alias="AZURE_OPENAI_API_KEY")
    azure_document_intelligence_key: Optional[str] = Field(
        default=None, alias="AZURE_DOCUMENT_INTELLIGENCE_KEY"
    )

    def model_post_init(self, __context) -> None:
        if not self.azure_openai_api_key:
            self.azure_openai_api_key = self._get_secret("azure-openai-api-key")

        if not self.azure_document_intelligence_key:
            self.azure_document_intelligence_key = self._get_secret(
                "azure-document-intelligence-key"
            )

    def _get_secret(self, secret_name: str) -> str:
        if not self.key_vault_name:
            raise ValueError("KEY_VAULT_NAME is required to load Azure secrets from Key Vault.")

        vault_url = f"https://{self.key_vault_name}.vault.azure.net"
        credential = DefaultAzureCredential()
        client = SecretClient(vault_url=vault_url, credential=credential)

        secret = client.get_secret(secret_name)
        if not secret or not secret.value:
            raise ValueError(f"Secret '{secret_name}' was not found in Key Vault.")

        return secret.value


@lru_cache
def get_settings() -> Settings:
    return Settings()
