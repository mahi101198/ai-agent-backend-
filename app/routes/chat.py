"""
Chat endpoint for AI agent interactions.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.request import ChatRequest
from app.schemas.response import ChatResponse, ErrorResponse
from app.auth.verify_token import UserContext, get_current_user
from app.agent.dependencies import build_agent_deps
from app.agent.agent import run_agent


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "",
    response_model=ChatResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def chat(
    request: ChatRequest,
    user: UserContext = Depends(get_current_user)
) -> ChatResponse:
    """
    Chat with the AI support agent.
    
    Requires Firebase authentication via Bearer token.
    
    Args:
        request: Chat request with user message
        user: Authenticated user context (injected by dependency)
        
    Returns:
        Structured response from the AI agent
        
    Raises:
        HTTPException: 401 for auth failures, 500 for agent errors
    """
    try:
        # Build agent dependencies from authenticated user
        deps = build_agent_deps(user)
        
        # Run agent with user context
        response = await run_agent(request.message, deps)
        
        return ChatResponse(
            type=response.type,
            message=response.message,
            data=response.data
        )
    
    except Exception as e:
        # Log error in production
        print(f"Agent error: {str(e)}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your request"
        )
