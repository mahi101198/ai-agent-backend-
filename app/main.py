"""
FastAPI application entry point.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.firebase import initialize_firebase
from app.routes import chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Initializes Firebase on startup.
    """
    # Startup
    initialize_firebase()
    yield
    # Shutdown (if needed)


# Create FastAPI app
app = FastAPI(
    title="AI Ecommerce Support API",
    description="AI-powered customer support backend using Pydantic AI and Firebase",
    version="1.0.0",
    lifespan=lifespan
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(chat.router)


# Health check endpoint
@app.get("/", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
