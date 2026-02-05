"""
Conversation and Message models for the chat API.
These models define the database schema for storing conversation history.
"""
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import UUID
import json

if TYPE_CHECKING:
    from backend.src.models.user import User  # Adjust import based on your user model location


class Conversation(SQLModel, table=True):
    """Conversation model representing a chat conversation."""
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", nullable=False)  # Changed from "users.id" to "user.id"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

    # Relationships
    messages: list["Message"] = Relationship(back_populates="conversation", cascade_delete=True)
    user: "User" = Relationship()


class Message(SQLModel, table=True):
    """Message model representing individual messages in a conversation."""
    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", nullable=False)  # Changed from "users.id" to "user.id"
    conversation_id: int = Field(foreign_key="conversations.id", nullable=False)
    role: str = Field(nullable=False)  # Enum: "user" | "assistant"
    content: str = Field(nullable=False)
    tool_calls: Optional[str] = Field(default=None)  # JSON string for tool invocation metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")
    user: "User" = Relationship()


# Helper functions for role validation
def validate_role(role: str) -> bool:
    """Validate that the role is either 'user' or 'assistant'."""
    return role in ["user", "assistant"]


def serialize_tool_calls(tool_calls: Optional[list]) -> Optional[str]:
    """Serialize tool calls to JSON string for database storage."""
    if not tool_calls:
        return None
    try:
        return json.dumps(tool_calls)
    except (TypeError, ValueError):
        return None


def deserialize_tool_calls(tool_calls_str: Optional[str]) -> Optional[list]:
    """Deserialize tool calls from JSON string from database."""
    if not tool_calls_str:
        return None
    try:
        return json.loads(tool_calls_str)
    except (TypeError, ValueError):
        return None