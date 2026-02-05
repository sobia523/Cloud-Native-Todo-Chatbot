"""
Chat API endpoint implementation for the conversation feature.
This module implements the chat API endpoints with JWT authentication.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any, Optional
from uuid import UUID
import logging

from sqlalchemy.orm import Session
from .deps import get_db_session
from ..database.conversation_crud import (
    create_conversation, get_conversation_by_id, get_conversations_by_user,
    create_message, get_messages_for_conversation
)
from ..auth.middleware import get_current_user
from ..models.user import User
from ..agents.ai_agent_service import get_ai_agent_service

router = APIRouter(tags=["chat"])

logger = logging.getLogger(__name__)


@router.post("/{user_id}/chat")
async def chat_endpoint(
    user_id: str,
    message_request: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_db_session)
):
    """
    Process a natural language message from a user and return an AI-generated response
    with optional tool call metadata.

    Args:
        user_id: The ID of the user sending the message (UUID string)
        message_request: Contains 'message' and optional 'conversation_id'
        current_user: The authenticated user (from JWT validation)
        db_session: Database session dependency

    Returns:
        Dict containing response, conversation_id, tool_calls, and metadata
    """
    try:
        # Validate that the authenticated user matches the user_id in the path
        if str(current_user.id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not have access to this conversation"
            )

        # Extract user_id as UUID
        user_uuid = UUID(user_id)

        # Extract message and conversation_id from request
        message_content = message_request.get("message")
        if not message_content:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Message field is required"
            )

        conversation_id = message_request.get("conversation_id")
        logger.info(f"Chat request from user {user_id} for conversation {conversation_id}")

        # Create conversation service
        from ..services.conversation_service import ConversationService
        conversation_service = ConversationService(db_session)

        # If no conversation_id provided, create a new conversation
        if not conversation_id:
            conversation = create_conversation(db_session, user_uuid)
            conversation_id = conversation.id
        else:
            # Verify that the conversation belongs to the user
            conversation = get_conversation_by_id(db_session, conversation_id, user_uuid)
            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User does not have access to this conversation"
                )

        # Add the user's message to the conversation
        user_message = create_message(
            db_session,
            user_uuid,
            conversation_id,
            "user",
            message_content
        )

        # Reconstruct conversation history for the AI agent
        conversation_history = conversation_service.reconstruct_conversation_history(
            conversation_id,
            user_uuid
        )

        # Get the AI agent service and process the message
        ai_agent_service = get_ai_agent_service()
        ai_response = ai_agent_service.process_request(
            user_message=message_content,
            user_id=str(user_uuid),
            conversation_history=conversation_history
        )

        # Add the AI's response to the conversation
        ai_message = create_message(
            db_session,
            user_uuid,
            conversation_id,
            "assistant",
            ai_response.response,
            ai_response.tool_calls
        )

        # Prepare the response
        response_data = {
            "response": ai_response.response,
            "conversation_id": conversation_id,
            "tool_calls": ai_response.tool_calls,
            "metadata": ai_response.metadata
        }

        return response_data

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat request"
        )


@router.get("/users/{user_id}/conversations")
async def get_user_conversations(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_db_session)
):
    """
    List all conversations for a specific user.

    Args:
        user_id: The ID of the user whose conversations to retrieve (UUID string)
        current_user: The authenticated user (from JWT validation)
        db_session: Database session dependency

    Returns:
        Dict containing list of conversations
    """
    try:
        # Validate that the authenticated user matches the user_id in the path
        if str(current_user.id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not have access to this conversation"
            )

        # Extract user_id as UUID
        user_uuid = UUID(user_id)

        # Get conversations for the user
        conversations = get_conversations_by_user(db_session, user_uuid)

        # Format the response
        conversations_list = []
        for conv in conversations:
            conversations_list.append({
                "id": conv.id,
                "user_id": str(conv.user_id),
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            })

        return {"conversations": conversations_list}

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error retrieving conversations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversations"
        )


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_db_session)
):
    """
    Get all messages in a specific conversation.

    Args:
        conversation_id: The ID of the conversation to retrieve messages from
        current_user: The authenticated user (from JWT validation)
        db_session: Database session dependency

    Returns:
        Dict containing list of messages
    """
    try:
        # Extract user_id as UUID
        user_uuid = current_user.id
        logger.info(f"Retrieving messages for conversation {conversation_id} for user {user_uuid}")

        # Get messages for the conversation
        try:
            messages = get_messages_for_conversation(db_session, conversation_id, user_uuid)
        except ValueError as e:
            logger.warning(f"Conversation not found or unauthorized: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )

        # Format the response
        messages_list = []
        for msg in messages:
            message_dict = {
                "id": msg.id,
                "user_id": str(msg.user_id),
                "conversation_id": msg.conversation_id,
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            }

            # Add tool_calls if present
            if msg.tool_calls:
                import json
                try:
                    message_dict["tool_calls"] = json.loads(msg.tool_calls)
                except json.JSONDecodeError:
                    # If JSON parsing fails, skip the tool_calls
                    pass

            messages_list.append(message_dict)

        return {"messages": messages_list}

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error retrieving conversation messages: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversation messages"
        )