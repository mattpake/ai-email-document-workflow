import os

from dotenv import load_dotenv

from app.core.settings import get_settings


if __name__ == "__main__":
    load_dotenv()

    settings = get_settings()

    print(f"KEY_VAULT_NAME available: {bool(os.getenv('KEY_VAULT_NAME'))}")
    print(f"KEY_VAULT_URL resolved: {settings.key_vault_url}")
    print(f"azure_openai_api_key truthy: {bool(settings.azure_openai_api_key)}")
    print(
        "azure_document_intelligence_key truthy: "
        f"{bool(settings.azure_document_intelligence_key)}"
    )
