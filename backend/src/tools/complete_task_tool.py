"""
MCP tool for completing tasks.
"""

from typing import Dict, Any
from sqlmodel import Session, select
from pydantic import BaseModel
from .schemas import CompleteTaskRequest, CompleteTaskResponse
from ..models.task import Task, TaskStatus
from .framework import BaseTaskTool
from uuid import UUID


class CompleteTaskTool(BaseTaskTool):
    """
    MCP tool for completing tasks.
    """

    def __init__(self):
        super().__init__(
            name="complete_task",
            description="Mark a task as completed"
        )

    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the complete_task tool.

        Args:
            params: Parameters for the tool execution
                    Expected: {'task_id': UUID, 'user_id': UUID}
            user_id: ID of the authenticated user (should match params['user_id'])

        Returns:
            Dict: Result of the tool execution
        """
        try:
            # Validate parameters
            request = CompleteTaskRequest(**params)

            # Verify user_id consistency
            if str(request.user_id) != user_id:
                return {
                    "success": False,
                    "error": "User ID mismatch - unauthorized access attempt",
                }

            # Update task in database
            from ..database.connection import get_sync_session
            from contextlib import contextmanager

            @contextmanager
            def get_session():
                session = next(get_sync_session())
                try:
                    yield session
                    session.commit()
                except Exception:
                    session.rollback()
                    raise
                finally:
                    session.close()

            with get_session() as session:
                # Get the task
                task = self.get_task_by_id(session, request.task_id)

                if not task:
                    return {
                        "success": False,
                        "error": f"Task with ID {request.task_id} not found"
                    }

                # Verify user has access to this task
                has_access, _ = self.validate_user_access(session, request.task_id, user_id)
                if not has_access:
                    return {
                        "success": False,
                        "error": f"Access denied to task with ID {request.task_id}"
                    }

                # Update task status to completed
                task.status = TaskStatus.completed
                session.add(task)

                response = CompleteTaskResponse(
                    success=True,
                    message=f"Task '{task.title}' marked as completed"
                )

                return response.model_dump()

        except Exception as e:
            self.logger.error(f"Error in complete_task tool: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to complete task: {str(e)}"
            }


# Global instance
complete_task_tool = CompleteTaskTool()


def get_complete_task_tool() -> CompleteTaskTool:
    """
    Get the complete_task tool instance.

    Returns:
        CompleteTaskTool: The complete_task tool instance
    """
    return complete_task_tool