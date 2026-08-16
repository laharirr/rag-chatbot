from pydantic import BaseModel
from datetime import datetime

class DocumentResponse(BaseModel):
    id: int
    filename: str
    status: str
    chunk_count: int
    uploaded_at: datetime

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    question: str
    document_ids: list[int] | None = None  # optional: restrict search to specific docs
    k: int = 4  # number of chunks to retrieve

class SourceChunk(BaseModel):
    content: str
    filename: str
    page: int | None = None

class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]