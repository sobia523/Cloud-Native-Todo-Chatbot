"""
MCP tool for listing tasks for a user.
"""

from typing import Dict, Any
from sqlmodel import Session, select
from pydantic import BaseModel
from .schemas import ListTasksRequest, ListTasksResponse, TaskResponse
from ..models.task import Task, TaskStatus
from .framework import BaseTaskTool
from uuid import UUID


class ListTasksTool(BaseTaskTool):
    """
    MCP tool for listing tasks for a user.
    """

    def __init__(self):
        super().__init__(
            name="list_tasks",
            description="List tasks for the user with optional status filtering"
        )

    def execute(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Execute the list_tasks tool.

        Args:
            params: Parameters for the tool execution
                    Expected: {'status_filter': str, 'user_id': UUID}
            user_id: ID of the authenticated user (should match params['user_id'])

        Returns:
            Dict: Result of the tool execution
        """
        try:
            # Validate parameters
            request = ListTasksRequest(**params)

            # Verify user_id consistency
            if str(request.user_id) != user_id:
                return {
                    "success": False,
                    "error": "User ID mismatch - unauthorized access attempt",
                }

            # Query tasks from database
            from ..database.connection import get_sync_session
            from contextlib import contextmanager

            @contextmanager
            def get_session():
                session = next(get_sync_session())
                try:
                    yield session
                finally:
                    session.close()

            with get_session() as session:
                # Build query based on status filter
                query = select(Task).where(Task.user_id == request.user_id)

                if request.status_filter and request.status_filter != "all":
                    if request.status_filter in ["pending", "completed"]:
                        query = query.where(Task.status == request.status_filter)

                tasks = session.exec(query).all()

                # Convert to response format
                task_responses = []
                for task in tasks:
                    task_resp = TaskResponse(
                        id=task.id,
                        title=task.title,
                        description=task.description,
                        status=task.status.value if hasattr(task.status, 'value') else task.status,
                        user_id=task.user_id,
                        created_at=task.created_at,
                        updated_at=task.updated_at
                    )
                    task_responses.append(task_resp)

                response = ListTasksResponse(
                    success=True,
                    tasks=task_responses
                )

                return response.model_dump()

        except Exception as e:
            self.logger.error(f"Error in list_tasks tool: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to list tasks: {str(e)}"
            }


# Global instance
list_tasks_tool = ListTasksTool()


def get_list_tasks_tool() -> ListTasksTool:
    """
    Get the list_tasks tool instance.

    Returns:
        ListTasksTool: The list_tasks tool instance
    """
    return list_tasks_tool