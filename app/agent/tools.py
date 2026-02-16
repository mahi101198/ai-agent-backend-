"""
MCP-style tools for the Pydantic AI agent.
All tools follow these security rules:
1. user_id is NEVER part of tool input schema
2. user_id is ALWAYS injected from RunContext.deps
3. All tools call the service layer, never Firestore directly
4. Ownership validation is performed where applicable
"""
from typing import Optional
from pydantic_ai import RunContext
from app.agent.models import AgentDeps, OrderStatusInput, ProductSearchInput
from app.services import firestore_service, product_service


async def get_order_status(
    ctx: RunContext[AgentDeps],
    order_input: OrderStatusInput
) -> dict:
    """
    Get order status and ETA.
    
    SECURITY: Validates that the order belongs to the authenticated user.
    
    Args:
        ctx: Runtime context with injected user dependencies
        order_input: Order ID to look up
        
    Returns:
        Order status information or error message
    """
    # Get user_id from injected context (NEVER from input)
    user_id = ctx.deps.uid
    
    # Fetch order from service layer
    order = await firestore_service.get_order(order_input.order_id)
    
    if not order:
        return {
            "error": "Order not found",
            "order_id": order_input.order_id
        }
    
    # CRITICAL: Validate ownership
    if order.get("user_id") != user_id:
        return {
            "error": "Order not found",  # Don't reveal existence
            "order_id": order_input.order_id
        }
    
    # Return safe order information
    return {
        "order_id": order_input.order_id,
        "status": order.get("status"),
        "eta": order.get("eta"),
        "items": order.get("items", [])
    }


async def get_wallet_balance(ctx: RunContext[AgentDeps]) -> dict:
    """
    Get user's wallet balance.
    
    Args:
        ctx: Runtime context with injected user dependencies
        
    Returns:
        Wallet balance information
    """
    # Get user_id from injected context
    user_id = ctx.deps.uid
    
    # Fetch wallet from service layer
    wallet = await firestore_service.get_wallet(user_id)
    
    if not wallet:
        return {
            "balance": 0,
            "currency": "USD"
        }
    
    return {
        "balance": wallet.get("balance", 0),
        "currency": wallet.get("currency", "USD")
    }


async def get_user_profile(ctx: RunContext[AgentDeps]) -> dict:
    """
    Get user profile information.
    
    Args:
        ctx: Runtime context with injected user dependencies
        
    Returns:
        Safe user profile fields
    """
    # Get user_id from injected context
    user_id = ctx.deps.uid
    
    # Fetch profile from service layer
    profile = await firestore_service.get_user_profile(user_id)
    
    if not profile:
        return {
            "error": "Profile not found"
        }
    
    # Return only safe fields
    return {
        "name": profile.get("name"),
        "email": profile.get("email"),
        "phone": profile.get("phone")
    }


async def search_products(
    ctx: RunContext[AgentDeps],
    search_input: ProductSearchInput
) -> dict:
    """
    Search for products by keyword.
    
    Args:
        ctx: Runtime context with injected user dependencies
        search_input: Search query
        
    Returns:
        List of matching products (max 5)
    """
    # Call product service
    products = await product_service.keyword_search(search_input.query, limit=5)
    
    return {
        "query": search_input.query,
        "results": products,
        "count": len(products)
    }
