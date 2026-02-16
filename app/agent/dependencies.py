"""
Dependency injection utilities for the agent.
"""
from app.auth.verify_token import UserContext
from app.agent.models import AgentDeps


def build_agent_deps(user: UserContext) -> AgentDeps:
    """
    Build agent dependencies from authenticated user context.
    
    Args:
        user: Authenticated user context from Firebase token
        
    Returns:
        AgentDeps with user information for tool injection
    """
    return AgentDeps(
        uid=user.uid,
        email=user.email
    )
