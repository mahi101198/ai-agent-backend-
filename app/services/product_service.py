"""
Product search service with keyword matching logic.
"""
from app.services.firestore_service import search_products as firestore_search_products


async def keyword_search(query: str, limit: int = 5) -> list[dict]:
    """
    Perform keyword search on products.
    
    This is a thin wrapper around the Firestore service for now,
    but can be extended to use external search services (Algolia, etc.)
    
    Args:
        query: Search query string
        limit: Maximum number of results
        
    Returns:
        List of matching products with safe fields
    """
    products = await firestore_search_products(query, limit)
    
    # Return only safe product information
    safe_products = []
    for product in products:
        safe_products.append({
            "id": product.get("id"),
            "name": product.get("name"),
            "description": product.get("description"),
            "category": product.get("category"),
            "price": product.get("price"),
            "stock": product.get("stock")
        })
    
    return safe_products
