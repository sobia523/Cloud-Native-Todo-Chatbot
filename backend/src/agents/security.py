"""
Security-first agent execution with authentication validation.
"""

from typing import Optional, Dict, Any
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from ..auth.ai_auth_middleware import get_authenticated_user_id
from ..database.connection import get_sync_session
from ..models.user import User
from ..models.task import Task
from sqlmodel import Session, select
from uuid import UUID
import logging


class SecurityContext(BaseModel):
    """
    Security context for agent execution containing validated user information.
    """
    user_id: str
    user_email: str
    user_name: str
    is_authenticated: bool = True


class AgentSecurityManager:
    """
    Manager for security-first agent execution with authentication validation.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.security = HTTPBearer(auto_error=False)

    def validate_user_authorization_for_task(self,
                                          session: Session,
                                          user_id: str,
                                          task_id: UUID) -> bool:
        """
        Validate that a user is authorized to perform operations on a specific task.

        Args:
            session: Database session
            user_id: ID of the authenticated user
            task_id: ID of the task to access

        Returns:
            bool: True if user is authorized, False otherwise
        """
        statement = select(Task).where(Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            self.logger.warning(f"Task {task_id} not found for user {user_id}")
            return False

        if str(task.user_id) != user_id:
            self.logger.warning(f"User {user_id} not authorized to access task {task_id}")
            return False

        return True

    def validate_tool_parameters(self, tool_name: str, params: Dict[str, Any]) -> bool:
        """
        Validate parameters for a specific tool.

        Args:
            tool_name: Name of the tool
            params: Parameters to validate

        Returns:
            bool: True if parameters are valid, False otherwise
        """
        required_fields = {
            "add_task": ["title", "user_id"],
            "list_tasks": ["user_id"],
            "complete_task": ["task_id", "user_id"],
            "delete_task": ["task_id", "user_id"],
            "update_task": ["task_id", "user_id"]
        }

        if tool_name not in required_fields:
            self.logger.error(f"Unknown tool: {tool_name}")
            return False

        required = required_fields[tool_name]

        for field in required:
            if field not in params:
                self.logger.error(f"Missing required field '{field}' for tool '{tool_name}'")
                return False

            if params[field] is None:
                self.logger.error(f"Field '{field}' cannot be None for tool '{tool_name}'")
                return False

        # Additional validations based on tool
        if tool_name == "add_task":
            if not isinstance(params["title"], str) or len(params["title"].strip()) == 0:
                self.logger.error("Task title cannot be empty")
                return False

        if tool_name in ["complete_task", "delete_task", "update_task"]:
            try:
                UUID(params["task_id"])  # Validate UUID format
            except ValueError:
                self.logger.error(f"Invalid task_id format: {params['task_id']}")
                return False

        try:
            UUID(params["user_id"])  # Validate UUID format
        except ValueError:
            self.logger.error(f"Invalid user_id format: {params['user_id']}")
            return False

        return True

    def get_security_context_from_credentials(self,
                                           credentials: Optional[HTTPAuthorizationCredentials],
                                           session: Session) -> SecurityContext:
        """
        Get security context from HTTP authorization credentials.

        Args:
            credentials: HTTP authorization credentials
            session: Database session

        Returns:
            SecurityContext: Validated security context

        Raises:
            HTTPException: If authentication fails
        """
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = credentials.credentials
        from ..auth.utils import verify_token
        import uuid

        token_data = verify_token(token)
        if token_data is None:
            self.logger.warning("Token verification failed")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id_str = token_data.get("user_id")
        if not user_id_str:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user_id",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            user_uuid = uuid.UUID(user_id_str)
        except ValueError:
            self.logger.error(f"Invalid UUID format in token: {user_id_str}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user ID format",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = session.get(User, user_uuid)
        if user is None:
            self.logger.warning(f"User not found for ID: {user_uuid}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return SecurityContext(
            user_id=str(user_uuid),
            user_email=user.email,
            user_name=user.name,
            is_authenticated=True
        )


# Global instance
security_manager = AgentSecurityManager()


def get_security_manager() -> AgentSecurityManager:
    """
    Get the security manager instance.

    Returns:
        AgentSecurityManager: The security manager instance
    """
    return security_manager


async def get_authenticated_user_security_context(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    session: Session = Depends(get_sync_session)
) -> SecurityContext:
    """
    Dependency to get authenticated user's security context.

    Args:
        credentials: HTTP authorization credentials
        session: Database session

    Returns:
        SecurityContext: Validated security context
    """
    return security_manager.get_security_context_from_credentials(credentials, session)