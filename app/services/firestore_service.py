"""
Firestore service layer - MCP-style abstraction for all database operations.
All tools must use this service layer instead of accessing Firestore directly.
"""
from typing import Optional
from datetime import datetime
from app.core.firebase import get_firestore_client


async def get_order(order_id: str) -> Optional[dict]:
    """
    Retrieve order document from Firestore.
    
    Args:
        order_id: The order document ID
        
    Returns:
        Order document data or None if not found
    """
    db = get_firestore_client()
    doc_ref = db.collection("orders").document(order_id)
    doc = await doc_ref.get()
    
    if doc.exists:
        return doc.to_dict()
    return None


async def get_wallet(uid: str) -> Optional[dict]:
    """
    Retrieve wallet document for a user.
    
    Args:
        uid: User ID
        
    Returns:
        Wallet document data or None if not found
    """
    db = get_firestore_client()
    doc_ref = db.collection("wallets").document(uid)
    doc = await doc_ref.get()
    
    if doc.exists:
        return doc.to_dict()
    return None


async def get_user_profile(uid: str) -> Optional[dict]:
    """
    Retrieve user profile document.
    
    Args:
        uid: User ID
        
    Returns:
        User profile data or None if not found
    """
    db = get_firestore_client()
    doc_ref = db.collection("users").document(uid)
    doc = await doc_ref.get()
    
    if doc.exists:
        return doc.to_dict()
    return None


async def search_products(query: str, limit: int = 5) -> list[dict]:
    """
    Search products by keyword.
    
    Note: This is a simple implementation. For production, consider using
    Algolia, Elasticsearch, or Firebase Extensions for full-text search.
    
    Args:
        query: Search query string
        limit: Maximum number of results
        
    Returns:
        List of product documents
    """
    db = get_firestore_client()
    query_lower = query.lower()
    
    # Fetch all products (in production, use pagination or external search)
    products_ref = db.collection("products")
    docs = await products_ref.limit(100).get()
    
    results = []
    for doc in docs:
        product = doc.to_dict()
        product["id"] = doc.id
        
        # Simple keyword matching
        name = product.get("name", "").lower()
        description = product.get("description", "").lower()
        category = product.get("category", "").lower()
        
        if (query_lower in name or 
            query_lower in description or 
            query_lower in category):
            results.append(product)
            
            if len(results) >= limit:
                break
    
    return results


async def save_conversation_message(uid: str, role: str, content: str) -> None:
    """
    Save a conversation message to Firestore.
    
    Args:
        uid: User ID
        role: Message role ('user' or 'assistant')
        content: Message content
    """
    db = get_firestore_client()
    messages_ref = db.collection("conversations").document(uid).collection("messages")
    
    await messages_ref.add({
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow()
    })


async def get_conversation_history(uid: str, limit: int = 10) -> list[dict]:
    """
    Retrieve recent conversation history for a user.
    
    Args:
        uid: User ID
        limit: Maximum number of messages to retrieve
        
    Returns:
        List of messages ordered by timestamp (most recent first)
    """
    db = get_firestore_client()
    messages_ref = (
        db.collection("conversations")
        .document(uid)
        .collection("messages")
        .order_by("timestamp", direction="DESCENDING")
        .limit(limit)
    )
    
    docs = await messages_ref.get()
    messages = []
    
    for doc in docs:
        msg = doc.to_dict()
        messages.append(msg)
    
    # Reverse to get chronological order (oldest first)
    messages.reverse()
    return messages
