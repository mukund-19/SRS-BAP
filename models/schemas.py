from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    message: str


class ProcessResponse(BaseModel):
    file_id: str
    status: str
    total_chunks: int
    message: str
    download_url: Optional[str] = None


class ErrorResponse(BaseModel):
    error: str
    details: Optional[str] = None
