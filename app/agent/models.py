"""
Pydantic models for the AI agent.
Includes dependencies, tool inputs, and structured response models.
"""
from typing import Optional, Literal
from pydantic import BaseModel, Field


class AgentDeps(BaseModel):
    """
    Agent dependencies injected into every tool call.
    Contains user context that must never be part of tool input schemas.
    """
    uid: str = Field(..., description="User ID from Firebase authentication")
    email: str = Field(..., description="User email from Firebase authentication")


class AgentResponse(BaseModel):
    """
    Structured response format from the AI agent.
    All agent responses must conform to this schema.
    """
    type: Literal["text", "order_status", "wallet", "profile", "product_list"] = Field(
        ..., 
        description="Response type indicating the kind of data included"
    )
    message: str = Field(..., description="Human-readable message from the agent")
    data: Optional[dict] = Field(None, description="Structured data payload")


# Tool Input Models
# CRITICAL: user_id must NEVER be in these models - it's injected from deps

class OrderStatusInput(BaseModel):
    """Input for get_order_status tool."""
    order_id: str = Field(..., description="The order ID to look up")


class ProductSearchInput(BaseModel):
    """Input for search_products tool."""
    query: str = Field(..., min_length=1, description="Search query for products")
