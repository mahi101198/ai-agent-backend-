"""
Pydantic AI agent setup with Gemini model and conversation memory.
"""
from pydantic_ai import Agent
from pydantic_ai.models.gemini import GeminiModel
from app.core.config import get_settings
from app.agent.models import AgentDeps, AgentResponse
from app.agent import tools
from app.services import firestore_service


# System prompt for the ecommerce support agent
SYSTEM_PROMPT = """You are an ecommerce customer support agent.

Your role is to help customers with:
- Order status and tracking
- Wallet balance inquiries
- Profile information
- Product searches

IMPORTANT RULES:
1. Use tools when data is required - never guess user data
2. Always call the appropriate tool for:
   - Order information → use get_order_status
   - Wallet balance → use get_wallet_balance
   - Profile details → use get_user_profile
   - Product searches → use search_products
3. Always respond in structured JSON matching the AgentResponse schema
4. Do not fabricate data - if a tool returns an error, communicate that to the user
5. Be helpful, professional, and concise

Response format:
- Set "type" to match the data you're returning
- Provide a clear "message" for the user
- Include relevant "data" when applicable
"""


# Initialize Gemini model
settings = get_settings()
model = GeminiModel(
    model_name=settings.MODEL_NAME,
    api_key=settings.GOOGLE_API_KEY
)


# Create the agent with typed dependencies and result
agent = Agent(
    model=model,
    deps_type=AgentDeps,
    result_type=AgentResponse,
    system_prompt=SYSTEM_PROMPT
)


# Register tools
agent.tool(tools.get_order_status)
agent.tool(tools.get_wallet_balance)
agent.tool(tools.get_user_profile)
agent.tool(tools.search_products)


async def run_agent(message: str, deps: AgentDeps) -> AgentResponse:
    """
    Run the agent with conversation memory.
    
    Args:
        message: User message
        deps: Agent dependencies with user context
        
    Returns:
        Structured AgentResponse
    """
    # Load conversation history
    history = await firestore_service.get_conversation_history(deps.uid, limit=10)
    
    # Format history for context (simple string format)
    context_messages = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        context_messages.append(f"{role}: {content}")
    
    # Build full prompt with history
    if context_messages:
        history_context = "\n".join(context_messages[-6:])  # Last 3 exchanges
        full_message = f"Previous conversation:\n{history_context}\n\nCurrent message: {message}"
    else:
        full_message = message
    
    # Save user message
    await firestore_service.save_conversation_message(deps.uid, "user", message)
    
    # Run agent
    result = await agent.run(full_message, deps=deps)
    
    # Save assistant response
    await firestore_service.save_conversation_message(
        deps.uid, 
        "assistant", 
        result.data.message
    )
    
    return result.data
