from pydantic import BaseModel


class ParsingResponse(BaseModel):
    message_id: str
    raw_file_location: str | None = None
    raw_extracted_text: str
    message: str
