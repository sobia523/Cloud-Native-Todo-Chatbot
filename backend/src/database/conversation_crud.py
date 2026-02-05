"""
Database CRUD operations for conversations and messages.
This module provides direct database access functions for conversation entities.
"""
from typing import List, Optional
from uuid import UUID

from sqlmodel import Session, select
from ..models.conversation import (
    Conversation, Message, validate_role, serialize_tool_calls, deserialize_tool_calls
)


def create_conversation(db_session: Session, user_id: UUID) -> Conversation:
    """Create a new conversation record in the database."""
    conversation = Conversation(user_id=user_id)
    db_session.add(conversation)
    db_session.commit()
    db_session.refresh(conversation)
    return conversation


def get_conversation_by_id(db_session: Session, conversation_id: int, user_id: UUID) -> Optional[Conversation]:
    """Get a specific conversation by ID for a specific user (enforcing user isolation)."""
    statement = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    )
    return db_session.exec(statement).first()


def get_conversations_by_user(db_session: Session, user_id: UUID) -> List[Conversation]:
    """Get all conversations for a specific user."""
    statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc())
    return db_session.exec(statement).all()


def create_message(
    db_session: Session,
    user_id: UUID,
    conversation_id: int,
    role: str,
    content: str,
    tool_calls: Optional[list] = None
) -> Message:
    """Create a new message in the database."""
    # Validate role
    if not validate_role(role):
        raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")

    # Serialize tool calls if provided
    tool_calls_json = serialize_tool_calls(tool_calls)

    # Verify that the conversation belongs to the user
    conversation = get_conversation_by_id(db_session, conversation_id, user_id)
    if not conversation:
        raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

    message = Message(
        user_id=user_id,
        conversation_id=conversation_id,
        role=role,
        content=content,
        tool_calls=tool_calls_json
    )

    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)

    return message


def get_messages_for_conversation(db_session: Session, conversation_id: int, user_id: UUID) -> List[Message]:
    """Get all messages for a specific conversation, enforcing user isolation."""
    # Verify that the conversation belongs to the user
    conversation = get_conversation_by_id(db_session, conversation_id, user_id)
    if not conversation:
        raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

    statement = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc())

    return db_session.exec(statement).all()


def get_latest_message_for_conversation(db_session: Session, conversation_id: int, user_id: UUID) -> Optional[Message]:
    """Get the latest message for a specific conversation, enforcing user isolation."""
    # Verify that the conversation belongs to the user
    conversation = get_conversation_by_id(db_session, conversation_id, user_id)
    if not conversation:
        raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

    statement = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.desc()).limit(1)

    return db_session.exec(statement).first()


def get_message_by_id(db_session: Session, message_id: int, user_id: UUID) -> Optional[Message]:
    """Get a specific message by ID for a specific user (enforcing user isolation)."""
    statement = select(Message).where(
        Message.id == message_id,
        Message.user_id == user_id
    )
    return db_session.exec(statement).first()