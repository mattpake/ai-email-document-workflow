import json

from openai import OpenAI

from app.adapters.ai.base import AIAdapter
from app.core.settings import get_settings


class AzureOpenAIAgentAdapter(AIAdapter):
    def __init__(self):
        settings = get_settings()

        api_key = settings.azure_openai_api_key
        base_url = settings.azure_openai_base_url
        model_deployment = settings.azure_openai_model_deployment

        if not api_key:
            raise ValueError("AZURE_OPENAI_API_KEY is not set")
        if not base_url:
            raise ValueError("AZURE_OPENAI_BASE_URL is not set")
        if not model_deployment:
            raise ValueError("AZURE_OPENAI_MODEL_DEPLOYMENT is not set")

        self.model_deployment = model_deployment
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

    def classify_document(self, subject: str) -> tuple[str, bool]:
        prompt = f"""
You are classifying an incoming business email/document.

Return JSON only.
Schema:
{{
  "document_type": "invoice" | "non_invoice" | "unclear",
  "review_required": true | false
}}

Subject:
{subject}
""".strip()

        response = self.client.responses.create(
            model=self.model_deployment,
            input=prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "document_classification",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "document_type": {
                                "type": "string",
                                "enum": ["invoice", "non_invoice", "unclear"]
                            },
                            "review_required": {
                                "type": "boolean"
                            }
                        },
                        "required": ["document_type", "review_required"],
                        "additionalProperties": False
                    }
                }
            }
        )

        data = json.loads(response.output_text)

        document_type = data.get("document_type", "unclear")
        review_required = bool(data.get("review_required", True))

        if document_type == "unclear":
            return "non_invoice", True

        return document_type, review_required

    def extract_invoice_fields(self, subject: str, raw_text: str | None = None) -> dict | None:
        source_text = raw_text or subject

        prompt = f"""
Extract invoice fields from the text.

Rules:
- invoice_date must be in YYYY-MM-DD format when possible
- subtotal, tax_amount, total_amount must be numeric values only
- currency should be a 3-letter code like USD or EUR when possible
- confidence_score must be a number between 0 and 1
- review_recommendation must be one of: auto_approve, review, reject
- if a field is missing, return null
- if extraction is uncertain, lower confidence_score and prefer review
- review_reason should briefly explain why the item should or should not be reviewed

Text:
{source_text}
""".strip()

        response = self.client.responses.create(
            model=self.model_deployment,
            input=prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "invoice_fields",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "vendor_name": {"type": ["string", "null"]},
                            "invoice_number": {"type": ["string", "null"]},
                            "invoice_date": {"type": ["string", "null"]},
                            "customer_name": {"type": ["string", "null"]},
                            "subtotal": {"type": ["number", "null"]},
                            "tax_amount": {"type": ["number", "null"]},
                            "total_amount": {"type": ["number", "null"]},
                            "currency": {"type": ["string", "null"]},
                            "confidence_score": {"type": ["number", "null"]},
                            "review_recommendation": {
                                "type": ["string", "null"],
                                "enum": ["auto_approve", "review", "reject", None]
                            },
                            "review_reason": {"type": ["string", "null"]}
                        },
                        "required": [
                            "vendor_name",
                            "invoice_number",
                            "invoice_date",
                            "customer_name",
                            "subtotal",
                            "tax_amount",
                            "total_amount",
                            "currency",
                            "confidence_score",
                            "review_recommendation",
                            "review_reason"
                        ],
                        "additionalProperties": False
                    }
                }
            }
        )

        data = json.loads(response.output_text)

        return {
            "vendor_name": data.get("vendor_name"),
            "invoice_number": data.get("invoice_number"),
            "invoice_date": data.get("invoice_date"),
            "customer_name": data.get("customer_name"),
            "subtotal": data.get("subtotal"),
            "tax_amount": data.get("tax_amount"),
            "total_amount": data.get("total_amount"),
            "currency": data.get("currency"),
            "confidence_score": data.get("confidence_score"),
            "review_recommendation": data.get("review_recommendation"),
            "review_reason": data.get("review_reason"),
        }
