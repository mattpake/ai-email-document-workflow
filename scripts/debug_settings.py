import os
from pathlib import Path

from dotenv import load_dotenv

from app.core.settings import get_settings


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    dotenv_path = project_root / ".env"

    loaded = load_dotenv(dotenv_path=dotenv_path, override=False)
    settings = get_settings()

    print(f"dotenv file exists: {dotenv_path.exists()} ({dotenv_path})")
    print(f"dotenv loaded: {loaded}")
    print(f"KEY_VAULT_NAME from env: {os.getenv('KEY_VAULT_NAME')}")
    print(f"KEY_VAULT_URL resolved: {settings.key_vault_url}")
    print(f"AZURE_OPENAI_API_KEY exists in env: {bool(os.getenv('AZURE_OPENAI_API_KEY'))}")
    print(
        "AZURE_DOCUMENT_INTELLIGENCE_KEY exists in env: "
        f"{bool(os.getenv('AZURE_DOCUMENT_INTELLIGENCE_KEY'))}"
    )
    print(f"azure_openai_api_key truthy via settings: {bool(settings.azure_openai_api_key)}")
    print(
        "azure_document_intelligence_key truthy via settings: "
        f"{bool(settings.azure_document_intelligence_key)}"
    )
