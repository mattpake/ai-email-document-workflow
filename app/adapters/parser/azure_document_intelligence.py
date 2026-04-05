from app.adapters.parser.base import ParserAdapter


class AzureDocumentIntelligenceParser(ParserAdapter):
    def extract_text(self, file_path: str | None) -> str:
        raise NotImplementedError(
            "AzureDocumentIntelligenceParser is a skeleton placeholder. "
            "Implement OCR/text extraction with Azure AI Document Intelligence here."
        )
