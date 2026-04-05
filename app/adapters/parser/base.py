from abc import ABC, abstractmethod


class ParserAdapter(ABC):
    @abstractmethod
    def extract_text(self, file_path: str | None) -> str:
        pass
