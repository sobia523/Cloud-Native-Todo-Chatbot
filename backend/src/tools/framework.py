"""
Framework for MCP tools used by the AI agent.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Protocol
from pydantic import BaseModel
from ..auth.ai_auth_middleware import validate_user_access_to_task
from ..models.task import Task, TaskStatus
from ..database.connection import get_sync_session
from sqlmodel import Session, select
from uuid import UUID
import logging


class MCPTool(ABC):
    """
    Abstract base class for all MCP tools.
    """

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the tool with the given parameters and user context.

        Args:
            params: Parameters for the tool execution
            user_id: ID of the authenticated user

        Returns:
            Dict: Result of the tool execution
        """
        pass


class TaskOwnershipValidator:
    """
    Validates that users can only operate on tasks they own.
    """

    @staticmethod
    def validate_task_ownership(session: Session, task_id: UUID, user_id: str) -> bool:
        """
        Validate that a user owns a specific task.

        Args:
            session: Database session
            task_id: ID of the task to check
            user_id: ID of the user

        Returns:
            bool: True if the user owns the task, False otherwise
        """
        statement = select(Task).where(Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            return False

        return str(task.user_id) == user_id


class BaseTaskTool(MCPTool):
    """
    Base class for task-related MCP tools with common functionality.
    """

    def __init__(self, name: str, description: str):
        super().__init__(name, description)

    def get_task_by_id(self, session: Session, task_id: UUID) -> Optional[Task]:
        """
        Retrieve a task by its ID.

        Args:
            session: Database session
            task_id: ID of the task to retrieve

        Returns:
            Task: The retrieved task or None if not found
        """
        statement = select(Task).where(Task.id == task_id)
        return session.exec(statement).first()

    def validate_user_access(self, session: Session, task_id: UUID, user_id: str) -> tuple[bool, Optional[Task]]:
        """
        Validate that the user can access a specific task.

        Args:
            session: Database session
            task_id: ID of the task to access
            user_id: ID of the user

        Returns:
            tuple: (is_valid, task_object) where is_valid indicates if access is allowed
        """
        task = self.get_task_by_id(session, task_id)
        if not task:
            return False, None

        if str(task.user_id) != user_id:
            return False, task

        return True, task