from typing import Literal
from pydantic import BaseModel

class HealthResponse(BaseModel):
    """Public service health response."""

    status: Literal["ok"] = "ok"
    service: str
    version: str

class ErrorDetail(BaseModel):
    """Standard API error information."""

    code: str
    message: str

class ErrorResponse(BaseModel):
    """Standard API error response."""

    success: Literal[False] = False
    error: ErrorDetail
