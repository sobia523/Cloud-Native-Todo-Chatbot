"""
MCP tool for deleting tasks.
"""

from typing import Dict, Any
from sqlmodel import Session, delete
from pydantic import BaseModel
from .schemas import DeleteTaskRequest, DeleteTaskResponse
from ..models.task import Task
from .framework import BaseTaskTool
from uuid import UUID


class DeleteTaskTool(BaseTaskTool):
    """
    MCP tool for deleting tasks.
    """

    def __init__(self):
        super().__init__(
            name="delete_task",
            description="Delete a task from the user's todo list"
        )

    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the delete_task tool.

        Args:
            params: Parameters for the tool execution
                    Expected: {'task_id': UUID, 'user_id': UUID}
            user_id: ID of the authenticated user (should match params['user_id'])

        Returns:
            Dict: Result of the tool execution
        """
        try:
            # Validate parameters
            request = DeleteTaskRequest(**params)

            # Verify user_id consistency
            if str(request.user_id) != user_id:
                return {
                    "success": False,
                    "error": "User ID mismatch - unauthorized access attempt",
                }

            # Delete task from database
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
                # Get the task first to check access and get title for response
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

                # Delete the task
                statement = delete(Task).where(Task.id == request.task_id)
                result = session.exec(statement)

                if result.rowcount == 0:
                    return {
                        "success": False,
                        "error": f"Failed to delete task with ID {request.task_id}"
                    }

                response = DeleteTaskResponse(
                    success=True,
                    message=f"Task '{task.title}' deleted successfully"
                )

                return response.model_dump()

        except Exception as e:
            self.logger.error(f"Error in delete_task tool: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to delete task: {str(e)}"
            }


# Global instance
delete_task_tool = DeleteTaskTool()


def get_delete_task_tool() -> DeleteTaskTool:
    """
    Get the delete_task tool instance.

    Returns:
        DeleteTaskTool: The delete_task tool instance
    """
    return delete_task_tool