import os

from app.adapters.parser.base import ParserAdapter


class LocalParserAdapter(ParserAdapter):
    def extract_text(self, file_path: str | None) -> str:
        if not file_path:
            return "No file path available for parsing."

        if not os.path.exists(file_path):
            return f"File not found: {file_path}"

        _, ext = os.path.splitext(file_path.lower())

        if ext == ".txt":
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception as e:
                return f"Failed to read text file: {str(e)}"

        return f"OCR placeholder for file: {os.path.basename(file_path)}"
