from app.adapters.ai.base import AIAdapter


class AzureOpenAIAgentAdapter(AIAdapter):
    def classify_document(self, subject: str) -> tuple[str, bool]:
        raise NotImplementedError(
            "AzureOpenAIAgentAdapter is a skeleton placeholder. "
            "Implement document classification with Azure OpenAI / GPT Agent SDK here."
        )

    def extract_invoice_fields(self, subject: str, raw_text: str | None = None) -> dict | None:
        raise NotImplementedError(
            "AzureOpenAIAgentAdapter is a skeleton placeholder. "
            "Implement invoice field extraction with Azure OpenAI / GPT Agent SDK here."
        )
