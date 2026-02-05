"""
Placeholder for conversation management to maintain stateless design.
According to spec, full conversation persistence will be implemented in Spec-5.
This module provides the interface for conversation state management.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime


class ConversationMessage(BaseModel):
    """
    Represents a message in a conversation.
    """
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = datetime.now()
    tool_calls: Optional[List[Dict[str, Any]]] = None


class ConversationState(BaseModel):
    """
    Represents the state of a conversation (to be persisted in database in Spec-5).
    """
    conversation_id: str
    user_id: str
    messages: List[ConversationMessage] = []
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()


class StatelessConversationManager:
    """
    Manages conversation state in a stateless manner.
    NOTE: Actual persistence will be implemented in Spec-5.
    For now, this maintains the interface and design principles.
    """

    def __init__(self):
        # In a stateless design, we don't maintain in-memory state
        # All state should be passed explicitly or retrieved from database
        pass

    def create_conversation_state(self, user_id: str) -> ConversationState:
        """
        Create a new conversation state for a user.

        Args:
            user_id: ID of the user

        Returns:
            ConversationState: New conversation state
        """
        from uuid import uuid4
        return ConversationState(
            conversation_id=str(uuid4()),
            user_id=user_id
        )

    def add_message_to_conversation(self,
                                  conversation_state: ConversationState,
                                  role: str,
                                  content: str,
                                  tool_calls: Optional[List[Dict[str, Any]]] = None) -> ConversationState:
        """
        Add a message to the conversation state.

        Args:
            conversation_state: Current conversation state
            role: Role of the message sender ("user" or "assistant")
            content: Content of the message
            tool_calls: Optional tool calls made during the message

        Returns:
            ConversationState: Updated conversation state
        """
        message = ConversationMessage(
            role=role,
            content=content,
            tool_calls=tool_calls
        )
        conversation_state.messages.append(message)
        conversation_state.updated_at = datetime.now()
        return conversation_state

    def get_recent_messages(self,
                           conversation_state: ConversationState,
                           limit: int = 10) -> List[ConversationMessage]:
        """
        Get recent messages from the conversation.

        Args:
            conversation_state: Current conversation state
            limit: Maximum number of messages to return

        Returns:
            List[ConversationMessage]: Recent messages
        """
        return conversation_state.messages[-limit:] if len(conversation_state.messages) >= limit else conversation_state.messages


# Global instance
conversation_manager = StatelessConversationManager()


def get_conversation_manager() -> StatelessConversationManager:
    """
    Get the conversation manager instance.

    Returns:
        StatelessConversationManager: The conversation manager instance
    """
    return conversation_manager