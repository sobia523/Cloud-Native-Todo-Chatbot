"""
Schemas for MCP tools in the AI agent system.
"""

from pydantic import BaseModel
from typing import List, Optional, Literal
from uuid import UUID
import datetime


class TaskResponse(BaseModel):
    """
    Response model for task operations.
    """
    id: UUID
    title: str
    description: Optional[str] = None
    status: str  # "pending" or "completed"
    user_id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime


class AddTaskRequest(BaseModel):
    """
    Request schema for add_task MCP tool.
    """
    title: str
    description: Optional[str] = None
    user_id: UUID


class AddTaskResponse(BaseModel):
    """
    Response schema for add_task MCP tool.
    """
    success: bool
    task_id: Optional[UUID] = None
    error: Optional[str] = None


class ListTasksRequest(BaseModel):
    """
    Request schema for list_tasks MCP tool.
    """
    status_filter: Optional[Literal["all", "pending", "completed"]] = "all"
    user_id: UUID


class ListTasksResponse(BaseModel):
    """
    Response schema for list_tasks MCP tool.
    """
    success: bool
    tasks: List[TaskResponse] = []
    error: Optional[str] = None


class CompleteTaskRequest(BaseModel):
    """
    Request schema for complete_task MCP tool.
    """
    task_id: UUID
    user_id: UUID


class CompleteTaskResponse(BaseModel):
    """
    Response schema for complete_task MCP tool.
    """
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class DeleteTaskRequest(BaseModel):
    """
    Request schema for delete_task MCP tool.
    """
    task_id: UUID
    user_id: UUID


class DeleteTaskResponse(BaseModel):
    """
    Response schema for delete_task MCP tool.
    """
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class UpdateTaskRequest(BaseModel):
    """
    Request schema for update_task MCP tool.
    """
    task_id: UUID
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None  # "pending" or "completed"
    user_id: UUID


class UpdateTaskResponse(BaseModel):
    """
    Response schema for update_task MCP tool.
    """
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class ToolCallMetadata(BaseModel):
    """
    Metadata for tool calls.
    """
    tool_name: str
    parameters: dict
    result: dict
    timestamp: datetime.datetime = datetime.datetime.now()


class MCPToolResult(BaseModel):
    """
    Generic result wrapper for MCP tools.
    """
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    metadata: Optional[dict] = None