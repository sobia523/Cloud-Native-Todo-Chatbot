"""
MCP tool for updating tasks.
"""

from typing import Dict, Any
from sqlmodel import Session, select
from pydantic import BaseModel
from .schemas import UpdateTaskRequest, UpdateTaskResponse
from ..models.task import Task, TaskStatus
from .framework import BaseTaskTool
from uuid import UUID


class UpdateTaskTool(BaseTaskTool):
    """
    MCP tool for updating tasks.
    """

    def __init__(self):
        super().__init__(
            name="update_task",
            description="Update properties of a task in the user's todo list"
        )

    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the update_task tool.

        Args:
            params: Parameters for the tool execution
                    Expected: {'task_id': UUID, 'title': str, 'description': str, 'status': str, 'user_id': UUID}
            user_id: ID of the authenticated user (should match params['user_id'])

        Returns:
            Dict: Result of the tool execution
        """
        try:
            # Validate parameters
            request = UpdateTaskRequest(**params)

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

                # Update task properties if provided
                if request.title is not None:
                    task.title = request.title
                if request.description is not None:
                    task.description = request.description
                if request.status is not None:
                    # Validate status value
                    if request.status in ["pending", "completed"]:
                        task.status = TaskStatus(request.status)
                    else:
                        return {
                            "success": False,
                            "error": f"Invalid status value: {request.status}. Must be 'pending' or 'completed'"
                        }

                session.add(task)

                response = UpdateTaskResponse(
                    success=True,
                    message=f"Task '{task.title}' updated successfully"
                )

                return response.model_dump()

        except ValueError as ve:
            self.logger.error(f"Value error in update_task tool: {str(ve)}")
            return {
                "success": False,
                "error": f"Invalid value provided: {str(ve)}"
            }
        except Exception as e:
            self.logger.error(f"Error in update_task tool: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to update task: {str(e)}"
            }


# Global instance
update_task_tool = UpdateTaskTool()


def get_update_task_tool() -> UpdateTaskTool:
    """
    Get the update_task tool instance.

    Returns:
        UpdateTaskTool: The update_task tool instance
    """
    return update_task_tool