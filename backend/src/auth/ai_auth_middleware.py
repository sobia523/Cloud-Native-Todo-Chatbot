"""
Authentication middleware for AI agent operations with Better Auth validation.
"""

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from ..database.connection import get_sync_session
from ..auth.utils import verify_token
from ..models.user import User
from pydantic import BaseModel
import logging
import uuid

security = HTTPBearer(auto_error=False)
logger = logging.getLogger(__name__)


class AuthenticatedUser(BaseModel):
    """
    Represents an authenticated user for AI agent operations.
    """
    id: str
    email: str
    name: str


def get_authenticated_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: Session = Depends(get_sync_session)
) -> str:
    """
    Extract and validate the authenticated user ID from the JWT token.

    Args:
        credentials: HTTP authorization credentials from the request
        session: Database session for user lookup

    Returns:
        str: The authenticated user ID as a string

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
    token_data = verify_token(token)
    if token_data is None:
        logger.warning("Token verification failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user_id from token
    user_id_str = token_data.get("user_id")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user_id",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validate that user exists and is active
    try:
        user_uuid = uuid.UUID(user_id_str)
    except ValueError:
        logger.error(f"Invalid UUID format in token: {user_id_str}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID format",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = session.get(User, user_uuid)
    if user is None:
        logger.warning(f"User not found for ID: {user_uuid}")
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

    return str(user_uuid)


def validate_user_access_to_task(
    user_id: str,
    task_user_id: str
) -> bool:
    """
    Validate that the authenticated user has access to a specific task.

    Args:
        user_id: The ID of the authenticated user
        task_user_id: The ID of the user who owns the task

    Returns:
        bool: True if the user has access to the task
    """
    return user_id == task_user_id