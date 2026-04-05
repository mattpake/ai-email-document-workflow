from app.adapters.ai.base import AIAdapter


class MockAIAdapter(AIAdapter):
    def classify_document(self, subject: str) -> tuple[str, bool]:
        lowered = subject.lower()

        if "invoice" in lowered:
            return "invoice", False

        return "non_invoice", False

    def extract_invoice_fields(self, subject: str, raw_text: str | None = None) -> dict | None:
        lowered = subject.lower()

        if "high" in lowered:
            return {
                "vendor_name": "Demo Vendor",
                "invoice_number": "INV-HIGH-001",
                "total_amount": 25000.0,
                "currency": "EUR",
            }

        if "invalid" in lowered:
            return {
                "vendor_name": "Demo Vendor",
                "invoice_number": "",
                "total_amount": -50.0,
                "currency": "EUR",
            }

        if "missing-vendor" in lowered:
            return {
                "vendor_name": None,
                "invoice_number": "INV-002",
                "total_amount": 500.0,
                "currency": "EUR",
            }

        return {
            "vendor_name": "Demo Vendor",
            "invoice_number": "INV-001",
            "total_amount": 120.5,
            "currency": "EUR",
        }
