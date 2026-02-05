"""
AI chat endpoint for processing natural language todo requests.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ...agents.ai_agent_service import get_ai_agent_service, AgentResponse
from ...auth.ai_auth_middleware import get_authenticated_user_id
from ...database.connection import get_sync_session
from ...agents.error_handler import get_error_handler
import logging


class AIChatRequest(BaseModel):
    """
    Request model for the AI chat endpoint.
    """
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = []


class AIChatResponse(BaseModel):
    """
    Response model for the AI chat endpoint.
    """
    response: str
    tool_calls: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}


router = APIRouter(prefix="/ai", tags=["ai-chat"])
logger = logging.getLogger(__name__)
error_handler = get_error_handler()


@router.post("/chat", response_model=AIChatResponse)
async def process_ai_chat(
    request: AIChatRequest,
    user_id: str = Depends(get_authenticated_user_id),
    ai_service: "AIAgentService" = Depends(get_ai_agent_service)
) -> AIChatResponse:
    """
    Process a natural language message from a user and return an AI-generated response.

    Args:
        request: The chat request containing the user message and conversation history
        user_id: The ID of the authenticated user
        ai_service: The AI agent service instance

    Returns:
        AIChatResponse: The AI agent's response with optional tool call metadata
    """
    try:
        # Validate input
        if not request.message or not request.message.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Message field is required and cannot be empty"
            )

        # Process the request with the AI agent
        agent_response = ai_service.process_request(
            user_message=request.message,
            user_id=user_id,
            conversation_history=request.conversation_history
        )

        # Log successful processing
        logger.info(f"AI chat processed successfully for user {user_id}")

        return AIChatResponse(
            response=agent_response.response,
            tool_calls=agent_response.tool_calls,
            metadata=agent_response.metadata
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error and return a user-friendly message
        error_handler.log_error(e, "AI Chat Endpoint", user_id)

        logger.error(f"Error processing AI chat for user {user_id}: {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process AI request. Please try again later."
        )


# Health check endpoint
@router.get("/health")
async def ai_chat_health() -> Dict[str, str]:
    """
    Health check endpoint for the AI chat service.

    Returns:
        Dict: Health status information
    """
    return {"status": "healthy", "service": "ai-chat"}