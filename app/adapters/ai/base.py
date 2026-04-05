from abc import ABC, abstractmethod


class AIAdapter(ABC):
    @abstractmethod
    def classify_document(self, subject: str) -> tuple[str, bool]:
        pass

    @abstractmethod
    def extract_invoice_fields(self, subject: str, raw_text: str | None = None) -> dict | None:
        pass
