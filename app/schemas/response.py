"""
Response schemas for API endpoints.
"""
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    """Structured response from the AI agent."""
    type: Literal["text", "order_status", "wallet", "profile", "product_list"] = Field(
        ..., 
        description="Type of response indicating what kind of data is included"
    )
    message: str = Field(..., description="Human-readable message from the agent")
    data: Optional[dict] = Field(None, description="Structured data payload, if applicable")


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str = Field(..., description="Error message")
