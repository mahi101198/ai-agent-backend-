"""
Firebase ID token verification and user context extraction.
"""
from typing import Annotated
from fastapi import Header, HTTPException, status
from firebase_admin import auth
from pydantic import BaseModel


class UserContext(BaseModel):
    """User authentication context extracted from Firebase ID token."""
    uid: str
    email: str


async def verify_firebase_token(token: str) -> UserContext:
    """
    Verify Firebase ID token and extract user information.
    
    Args:
        token: Firebase ID token string
        
    Returns:
        UserContext with uid and email
        
    Raises:
        HTTPException: 401 if token is invalid or expired
    """
    try:
        # Verify the ID token
        decoded_token = auth.verify_id_token(token)
        
        # Extract user information
        uid = decoded_token.get("uid")
        email = decoded_token.get("email", "")
        
        if not uid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID"
            )
        
        return UserContext(uid=uid, email=email)
    
    except auth.InvalidIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(e)}"
        )


async def get_current_user(
    authorization: Annotated[str, Header()]
) -> UserContext:
    """
    FastAPI dependency to extract and verify user from Authorization header.
    
    Args:
        authorization: Authorization header value (expects "Bearer <token>")
        
    Returns:
        UserContext with verified user information
        
    Raises:
        HTTPException: 401 if authorization header is missing or invalid
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    # Parse Bearer token
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected: Bearer <token>"
        )
    
    token = parts[1]
    return await verify_firebase_token(token)
