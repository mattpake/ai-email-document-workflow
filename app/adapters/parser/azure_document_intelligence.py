import time
from urllib.parse import urlparse, unquote

from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.storage.blob import BlobServiceClient

from app.adapters.parser.base import ParserAdapter
from app.core.settings import get_settings


class AzureDocumentIntelligenceParser(ParserAdapter):
    def __init__(self):
        settings = get_settings()

        endpoint = settings.azure_document_intelligence_endpoint
        api_key = settings.azure_document_intelligence_key
        storage_account_url = settings.azure_storage_account_url

        if not endpoint:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT is not set")
        if not api_key:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_KEY is not set")
        if not storage_account_url:
            raise ValueError("AZURE_STORAGE_ACCOUNT_URL is not set")

        self.client = DocumentIntelligenceClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(api_key),
        )

        self.blob_service_client = BlobServiceClient(
            account_url=storage_account_url,
            credential=DefaultAzureCredential(),
        )

    def extract_text(self, file_path: str | None) -> str:
        if not file_path:
            return "No file path available for parsing."

        file_bytes = self._load_document_bytes(file_path)

        last_error = None
        for attempt in range(3):
            try:
                poller = self.client.begin_analyze_document(
                    "prebuilt-read",
                    body=file_bytes,
                )
                result = poller.result()

                lines = []
                if result.pages:
                    for page in result.pages:
                        if page.lines:
                            for line in page.lines:
                                lines.append(line.content)

                if not lines and getattr(result, "content", None):
                    return result.content

                return "\n".join(lines)

            except HttpResponseError as e:
                last_error = e
                if attempt < 2:
                    time.sleep(2)
                else:
                    raise

        raise last_error

    def _load_document_bytes(self, file_path: str) -> bytes:
        if file_path.startswith("https://"):
            return self._download_blob_bytes(file_path)

        with open(file_path, "rb") as f:
            return f.read()

    def _download_blob_bytes(self, blob_url: str) -> bytes:
        parsed = urlparse(blob_url)

        path_parts = parsed.path.lstrip("/").split("/", 1)
        if len(path_parts) != 2:
            raise ValueError(f"Invalid blob URL format: {blob_url}")

        container_name = path_parts[0]
        blob_name = unquote(path_parts[1])

        blob_client = self.blob_service_client.get_blob_client(
            container=container_name,
            blob=blob_name,
        )

        downloader = blob_client.download_blob()
        return downloader.readall()
