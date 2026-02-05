"""
AI agent service for processing natural language requests and orchestrating MCP tools.
Supports both OpenAI and Gemini (native).
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import google.generativeai as genai
from openai import OpenAI
from .error_handler import get_error_handler
from .security import get_security_manager
from ..config import settings
from ..database.connection import get_sync_session
from .conversation_manager import get_conversation_manager
from ..tools.add_task_tool import get_add_task_tool
from ..tools.list_tasks_tool import get_list_tasks_tool
from ..tools.complete_task_tool import get_complete_task_tool
from ..tools.delete_task_tool import get_delete_task_tool
from ..tools.update_task_tool import get_update_task_tool
from ..tools.schemas import ToolCallMetadata
import json
import logging
from datetime import datetime


class AgentResponse(BaseModel):
    """
    Response from the AI agent.
    """
    response: str
    tool_calls: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}


class AIAgentService:
    """
    Main service for the AI agent that processes natural language and orchestrates tools.
    Supports both OpenAI and Gemini AI providers.
    """

    def __init__(self):
        self.settings = settings
        self.error_handler = get_error_handler()
        self.security_manager = get_security_manager()
        self.conversation_manager = get_conversation_manager()
        self.logger = logging.getLogger(__name__)

        # Initialize AI client based on provider
        self.ai_provider = self.settings.ai_provider.lower()
        
        if self.ai_provider == "gemini":
            # Initialize Gemini client using native library
            genai.configure(api_key=self.settings.gemini_api_key)
            self.gemini_model = genai.GenerativeModel("gemini-flash-latest")
            self.logger.info(f"Initialized Gemini AI (Native) with model: gemini-flash-latest")
        else:
            # Use OpenAI
            self.openai_client = OpenAI(api_key=self.settings.openai_api_key)
            self.model_name = self.settings.openai_model
            self.logger.info(f"Initialized OpenAI with model: {self.model_name}")

        # Initialize tools
        self.tools = {
            "add_task": get_add_task_tool(),
            "list_tasks": get_list_tasks_tool(),
            "complete_task": get_complete_task_tool(),
            "delete_task": get_delete_task_tool(),
            "update_task": get_update_task_tool(),
        }

        # Define available functions for the agent (OpenAI format)
        self.available_functions = {
            "add_task": {
                "name": "add_task",
                "description": "Add a new task to the user's todo list",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "The title of the task"},
                        "description": {"type": "string", "description": "Optional description of the task"},
                        "user_id": {"type": "string", "description": "The ID of the user"}
                    },
                    "required": ["title", "user_id"]
                }
            },
            "list_tasks": {
                "name": "list_tasks",
                "description": "List tasks for the user with optional status filtering",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status_filter": {
                            "type": "string",
                            "enum": ["all", "pending", "completed"],
                            "description": "Filter tasks by status"
                        },
                        "user_id": {"type": "string", "description": "The ID of the user"}
                    },
                    "required": ["user_id"]
                }
            },
            "complete_task": {
                "name": "complete_task",
                "description": "Mark a task as completed",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "The ID of the task to complete"},
                        "user_id": {"type": "string", "description": "The ID of the user"}
                    },
                    "required": ["task_id", "user_id"]
                }
            },
            "delete_task": {
                "name": "delete_task",
                "description": "Delete a task from the user's todo list",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "The ID of the task to delete"},
                        "user_id": {"type": "string", "description": "The ID of the user"}
                    },
                    "required": ["task_id", "user_id"]
                }
            },
            "update_task": {
                "name": "update_task",
                "description": "Update properties of a task in the user's todo list",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "The ID of the task to update"},
                        "title": {"type": "string", "description": "New title for the task (optional)"},
                        "description": {"type": "string", "description": "New description for the task (optional)"},
                        "status": {
                            "type": "string",
                            "enum": ["pending", "completed"],
                            "description": "New status for the task (optional)"
                        },
                        "user_id": {"type": "string", "description": "The ID of the user"}
                    },
                    "required": ["task_id", "user_id"]
                }
            }
        }

    def _process_with_gemini(self, user_message: str, user_id: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> AgentResponse:
        """Process request using Gemini AI (Native)"""
        try:
            # Build conversation context
            context = (
                "You are a helpful AI assistant for managing a user's todo list. "
                "You can add, list, complete, delete, and update tasks. "
                "Always respond in a friendly and helpful manner. "
                "When a user wants to add a task, explain that you'll add it. "
                "When a user wants to see their tasks, explain that you'll list them. "
                "When a user wants to mark a task as done, explain that you'll complete it. "
                "When a user wants to remove a task, explain that you'll delete it. "
                "When a user wants to change a task, explain that you'll update it. "
                "After successfully completing an action, confirm it to the user in a friendly way.\n\n"
            )
            
            # Add conversation history
            if conversation_history:
                for msg in conversation_history:
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    context += f"{role}: {content}\n"
            
            # Add current message
            full_prompt = f"{context}\nUser: {user_message}\nAssistant:"
            
            # Generate response
            response = self.gemini_model.generate_content(full_prompt)
            response_text = response.text
            
            # Manual Tool Calling Detection (Keyword based for reliability)
            tool_calls_executed = []
            lower_message = user_message.lower()
            
            # ADD TASK
            if any(keyword in lower_message for keyword in ["add", "create", "new task"]):
                for keyword in ["add task", "create task", "add", "create"]:
                    if keyword in lower_message:
                        parts = user_message.split(keyword, 1)
                        if len(parts) > 1:
                            title = parts[1].strip()
                            # remove generic words like "to my list"
                            for suffix in ["to my list", "to my tasks", "to the list"]:
                                if title.lower().endswith(suffix):
                                    title = title[:-len(suffix)].strip()
                            
                            if title:
                                tool = self.tools.get("add_task")
                                if tool:
                                    result = tool.execute({"title": title, "user_id": user_id}, user_id)
                                    tool_calls_executed.append({
                                        "name": "add_task",
                                        "arguments": {"title": title, "user_id": user_id},
                                        "result": json.dumps(result)
                                    })
                                    response_text = f"I've added '{title}' to your tasks! {response_text}"
                                    break

            # LIST TASKS
            elif any(keyword in lower_message for keyword in ["list", "show", "what are my tasks", "my tasks"]):
                tool = self.tools.get("list_tasks")
                if tool:
                    result = tool.execute({"user_id": user_id}, user_id)
                    tool_calls_executed.append({
                        "name": "list_tasks",
                        "arguments": {"user_id": user_id},
                        "result": json.dumps(result)
                    })
                    
                    if result.get("success") and result.get("tasks"):
                        tasks = result["tasks"]
                        if not tasks:
                             response_text = "You don't have any tasks yet. Would you like to add one?"
                        else:
                            task_list = "\n".join([f"- {task['title']} ({task['status']})" for task in tasks])
                            response_text = f"Here are your tasks:\n{task_list}"
                    else:
                        response_text = "I couldn't list your tasks right now."

            return AgentResponse(
                response=response_text,
                tool_calls=tool_calls_executed,
                metadata={
                    "processing_time": datetime.now().isoformat(),
                    "model_used": "gemini-1.5-flash",
                    "provider": "gemini"
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error processing Gemini request: {str(e)}")
            with open("agent_error.log", "a") as f:
                import traceback
                f.write(f"\n--- Error at {datetime.now()} ---\n")
                f.write(f"Error: {str(e)}\n")
                f.write(traceback.format_exc())
            raise

    def process_request(self, user_message: str, user_id: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> AgentResponse:
        """
        Process a natural language request from a user.
        """
        try:
            if self.ai_provider == "gemini":
                return self._process_with_gemini(user_message, user_id, conversation_history)
            
            # OpenAI Processing
            # Prepare the messages
            messages = []
            
            messages.append({
                "role": "system",
                "content": (
                    "You are a helpful AI assistant for managing a user's todo list. "
                    "You can add, list, complete, delete, and update tasks. "
                    "Always respond in a friendly and helpful manner. "
                    "Use the available functions to interact with the user's tasks. "
                    "Remember to always include the user_id parameter when calling any function."
                )
            })

            if conversation_history:
                for msg in conversation_history:
                    messages.append(msg)

            messages.append({"role": "user", "content": user_message})

            response = self.openai_client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                tools=[{"type": "function", "function": func_def} for func_def in self.available_functions.values()],
                tool_choice="auto",
            )

            # Process the response
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            # Execute tool calls if any
            tool_results = []
            final_response_content = ""

            if tool_calls:
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    if "user_id" not in function_args:
                        function_args["user_id"] = user_id

                    tool = self.tools.get(function_name)
                    if tool:
                        result = tool.execute(function_args, user_id)

                        tool_call_metadata = ToolCallMetadata(
                            tool_name=function_name,
                            parameters=function_args,
                            result=result
                        )
                        self.logger.info(f"Tool execution: {tool_call_metadata.model_dump()}")

                        result_content = json.dumps(result)
                        tool_result = {
                            "name": function_name,
                            "content": result_content
                        }
                        tool_results.append(tool_result)

                messages.append(response_message)

                for tool_result in tool_results:
                    messages.append({
                        "role": "tool",
                        "content": tool_result["content"],
                        "name": tool_result["name"]
                    })

                final_response = self.openai_client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                )

                final_response_content = final_response.choices[0].message.content
            else:
                final_response_content = response_message.content

            return AgentResponse(
                response=final_response_content,
                tool_calls=[{
                    "name": tc.function.name,
                    "arguments": json.loads(tc.function.arguments),
                    "result": next((tr for tr in tool_results if tr["name"] == tc.function.name), {}).get("content", "{}")
                } for tc in tool_calls] if tool_calls else [],
                metadata={
                    "processing_time": datetime.now().isoformat(),
                    "model_used": self.model_name,
                    "provider": self.ai_provider
                }
            )

        except Exception as e:
            self.logger.error(f"Error processing AI request: {str(e)}")
            with open("agent_error.log", "a") as f:
                import traceback
                f.write(f"\n--- Error at {datetime.now()} ---\n")
                f.write(f"Error: {str(e)}\n")
                f.write(traceback.format_exc())
            
            self.error_handler.log_error(e, "AI Agent Processing", user_id)

            return AgentResponse(
                response="Sorry, I encountered an error processing your request. Please try again.",
                tool_calls=[],
                metadata={"error": str(e)}
            )


# Global instance
ai_agent_service = AIAgentService()


def get_ai_agent_service() -> AIAgentService:
    """
    Get the AI agent service instance.

    Returns:
        AIAgentService: The AI agent service instance
    """
    return ai_agent_service