"""
MCP tool for adding tasks to a user's todo list.
"""

from typing import Dict, Any
from sqlmodel import Session, select
from pydantic import BaseModel
from .schemas import AddTaskRequest, AddTaskResponse
from ..models.task import Task, TaskStatus
from .framework import BaseTaskTool
from uuid import UUID


class AddTaskTool(BaseTaskTool):
    """
    MCP tool for adding tasks to a user's todo list.
    """

    def __init__(self):
        super().__init__(
            name="add_task",
            description="Add a new task to the user's todo list"
        )

    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the add_task tool.

        Args:
            params: Parameters for the tool execution
                    Expected: {'title': str, 'description': str, 'user_id': UUID}
            user_id: ID of the authenticated user (should match params['user_id'])

        Returns:
            Dict: Result of the tool execution
        """
        try:
            # Validate parameters
            request = AddTaskRequest(**params)

            # Verify user_id consistency
            if str(request.user_id) != user_id:
                return {
                    "success": False,
                    "error": "User ID mismatch - unauthorized access attempt",
                }

            # Create task in database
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
                # Create new task
                new_task = Task(
                    title=request.title,
                    description=request.description,
                    status=TaskStatus.pending,  # New tasks start as pending
                    user_id=request.user_id
                )

                session.add(new_task)
                session.flush()  # Get the ID without committing

                # Refresh to get the full object with ID
                session.refresh(new_task)

                response = AddTaskResponse(
                    success=True,
                    task_id=new_task.id
                )

                return response.model_dump()

        except Exception as e:
            self.logger.error(f"Error in add_task tool: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to add task: {str(e)}"
            }


# Global instance
add_task_tool = AddTaskTool()


def get_add_task_tool() -> AddTaskTool:
    """
    Get the add_task tool instance.

    Returns:
        AddTaskTool: The add_task tool instance
    """
    return add_task_tool