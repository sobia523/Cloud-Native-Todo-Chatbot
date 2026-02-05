"""
Error handling and logging infrastructure for AI agent operations.
"""

import logging
from typing import Any, Dict, Optional
from pydantic import BaseModel
from fastapi import HTTPException, status
import traceback


class AIErrorDetail(BaseModel):
    """
    Detailed error information for AI agent operations.
    """
    error_type: str
    message: str
    details: Optional[Dict[str, Any]] = None
    traceback_info: Optional[str] = None


class AIAgentErrorHandler:
    """
    Centralized error handler for AI agent operations.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def log_error(self, error: Exception, context: str = "", user_id: Optional[str] = None):
        """
        Log an error with context and user information.

        Args:
            error: The exception that occurred
            context: Additional context about where the error occurred
            user_id: The ID of the user associated with the operation (if any)
        """
        error_detail = {
            "error_type": type(error).__name__,
            "message": str(error),
            "context": context,
            "user_id": user_id,
            "traceback": traceback.format_exc()
        }

        self.logger.error(f"AI Agent Error - Context: {context}, User: {user_id}", extra=error_detail)

    def handle_tool_error(self, error: Exception, tool_name: str, user_id: str, params: Dict[str, Any]) -> AIErrorDetail:
        """
        Handle errors that occur during MCP tool execution.

        Args:
            error: The exception that occurred
            tool_name: Name of the tool that failed
            user_id: ID of the user executing the tool
            params: Parameters passed to the tool

        Returns:
            AIErrorDetail: Structured error information
        """
        self.log_error(error, f"MCP Tool Execution - {tool_name}", user_id)

        return AIErrorDetail(
            error_type=type(error).__name__,
            message=f"Error executing {tool_name}: {str(error)}",
            details={
                "tool_name": tool_name,
                "user_id": user_id,
                "params": params
            },
            traceback_info=traceback.format_exc()
        )

    def handle_authentication_error(self, error: Exception, user_id: Optional[str] = None) -> AIErrorDetail:
        """
        Handle authentication/authorization errors.

        Args:
            error: The authentication error
            user_id: ID of the user (if known)

        Returns:
            AIErrorDetail: Structured error information
        """
        self.log_error(error, "Authentication/Authorization", user_id)

        return AIErrorDetail(
            error_type="AuthenticationError",
            message="Authentication failed",
            details={
                "user_id": user_id
            }
        )

    def handle_validation_error(self, error: Exception, user_id: Optional[str] = None) -> AIErrorDetail:
        """
        Handle validation errors for AI operations.

        Args:
            error: The validation error
            user_id: ID of the user (if known)

        Returns:
            AIErrorDetail: Structured error information
        """
        self.log_error(error, "Validation", user_id)

        return AIErrorDetail(
            error_type="ValidationError",
            message=str(error),
            details={
                "user_id": user_id
            }
        )

    def format_error_response(self, error_detail: AIErrorDetail, status_code: int = 500) -> Dict[str, Any]:
        """
        Format an error response for API return.

        Args:
            error_detail: Structured error information
            status_code: HTTP status code to return

        Returns:
            Dict: Formatted error response
        """
        return {
            "error": error_detail.error_type,
            "message": error_detail.message,
            "details": error_detail.details,
            "status_code": status_code
        }


# Global error handler instance
error_handler = AIAgentErrorHandler()


def get_error_handler() -> AIAgentErrorHandler:
    """
    Get the global error handler instance.

    Returns:
        AIAgentErrorHandler: The error handler instance
    """
    return error_handler