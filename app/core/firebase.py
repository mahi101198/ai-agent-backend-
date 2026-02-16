"""
Firebase Admin SDK initialization and client management.
"""
import firebase_admin
from firebase_admin import credentials, firestore
from app.core.config import get_settings

# Global flag to track initialization
_firebase_initialized = False


def initialize_firebase() -> None:
    """
    Initialize Firebase Admin SDK with service account credentials.
    Idempotent - safe to call multiple times.
    """
    global _firebase_initialized
    
    if _firebase_initialized:
        return
    
    settings = get_settings()
    cred = credentials.Certificate(settings.FIREBASE_SERVICE_ACCOUNT_PATH)
    firebase_admin.initialize_app(cred)
    _firebase_initialized = True


def get_firestore_client() -> firestore.AsyncClient:
    """
    Get Firestore async client.
    Ensures Firebase is initialized before returning client.
    
    Returns:
        firestore.AsyncClient: Async Firestore client instance
    """
    if not _firebase_initialized:
        initialize_firebase()
    
    return firestore.AsyncClient()
