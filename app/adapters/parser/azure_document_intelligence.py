from __future__ import annotations

from urllib.parse import urlparse

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobClient

from app.adapters.parser.base import ParserAdapter
from app.core.settings import get_settings


class AzureDocumentIntelligenceParser(ParserAdapter):
    def __init__(self) -> None:
        settings = get_settings()

        if not settings.azure_document_intelligence_endpoint:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT is not set")

        if not settings.azure_document_intelligence_key:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_KEY is not set")

        self.blob_credential = DefaultAzureCredential()
        self.client = DocumentIntelligenceClient(
            endpoint=settings.azure_document_intelligence_endpoint,
            credential=AzureKeyCredential(settings.azure_document_intelligence_key),
        )

    def extract_text(self, file_path: str | None) -> str:
        if not file_path:
            raise ValueError("file_path is required")

        blob_bytes = self._download_blob_bytes(file_path)

        poller = self.client.begin_analyze_document(
            "prebuilt-read",
            body=blob_bytes,
        )
        result = poller.result()

        lines: list[str] = []

        for page in getattr(result, "pages", []) or []:
            for line in getattr(page, "lines", []) or []:
                content = getattr(line, "content", None)
                if content:
                    lines.append(content)

        return "\n".join(lines).strip()

    def _download_blob_bytes(self, blob_url: str) -> bytes:
        parsed = urlparse(blob_url)

        if not parsed.scheme or not parsed.netloc or not parsed.path:
            raise ValueError(f"Invalid blob URL: {blob_url}")

        blob_client = BlobClient.from_blob_url(
            blob_url,
            credential=self.blob_credential,
        )

        downloader = blob_client.download_blob()
        return downloader.readall()
