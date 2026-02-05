"""
Conversation service layer for managing conversations and messages.
This service handles business logic for conversation operations.
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from sqlmodel import Session, select
from ..models.conversation import (
    Conversation, Message, validate_role, serialize_tool_calls, deserialize_tool_calls
)


class ConversationService:
    """Service class for handling conversation-related operations."""

    def __init__(self, db_session: Session):
        """Initialize the conversation service with a database session."""
        self.db_session = db_session

    def create_conversation(self, user_id: UUID) -> Conversation:
        """Create a new conversation for the given user."""
        conversation = Conversation(user_id=user_id)
        self.db_session.add(conversation)
        self.db_session.commit()
        self.db_session.refresh(conversation)
        return conversation

    def get_conversation_by_id(self, conversation_id: int, user_id: UUID) -> Optional[Conversation]:
        """Retrieve a conversation by its ID for a specific user (enforcing user isolation)."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        return self.db_session.exec(statement).first()

    def get_conversations_by_user(self, user_id: UUID) -> List[Conversation]:
        """Retrieve all conversations for a specific user."""
        statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc())
        return self.db_session.exec(statement).all()

    def add_message_to_conversation(
        self,
        user_id: UUID,
        conversation_id: int,
        role: str,
        content: str,
        tool_calls: Optional[list] = None
    ) -> Message:
        """Add a message to a conversation with proper user validation."""
        # Validate role
        if not validate_role(role):
            raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")

        # Serialize tool calls if provided
        tool_calls_json = serialize_tool_calls(tool_calls)

        # Verify that the conversation belongs to the user
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

        # Create and add the message
        message = Message(
            user_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=tool_calls_json
        )

        self.db_session.add(message)
        self.db_session.commit()
        self.db_session.refresh(message)

        # Update the conversation's updated_at timestamp
        conversation.updated_at = datetime.utcnow()
        self.db_session.add(conversation)
        self.db_session.commit()

        return message

    def get_messages_for_conversation(self, conversation_id: int, user_id: UUID) -> List[Message]:
        """Retrieve all messages for a conversation, enforcing user isolation."""
        # Verify that the conversation belongs to the user
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.asc())

        return self.db_session.exec(statement).all()

    def reconstruct_conversation_history(self, conversation_id: int, user_id: UUID) -> List[dict]:
        """Reconstruct conversation history in the format expected by the AI agent."""
        messages = self.get_messages_for_conversation(conversation_id, user_id)

        history = []
        for msg in messages:
            message_dict = {
                "role": msg.role,
                "content": msg.content
            }

            # Add tool calls if present
            if msg.tool_calls:
                deserialized_tool_calls = deserialize_tool_calls(msg.tool_calls)
                if deserialized_tool_calls:
                    message_dict["tool_calls"] = deserialized_tool_calls

            history.append(message_dict)

        return history