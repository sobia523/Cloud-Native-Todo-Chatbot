# Quickstart Guide: AI Agent & MCP Tooling (Todo AI Chatbot)

**Date**: 2026-02-04
**Feature**: AI Agent & MCP Tooling (Todo AI Chatbot)
**Branch**: 1-ai-agent-mcp

## Overview

This quickstart guide provides the essential information to set up and run the AI Agent & MCP Tooling feature for the Todo AI Chatbot. This feature enables natural language interaction with your todo list using OpenAI Agents and MCP tools.

## Prerequisites

- Python 3.11+
- Node.js 18+ (for frontend, if needed)
- OpenAI API key
- MCP SDK
- PostgreSQL database (Neon Serverless)
- Better Auth JWT secret

## Environment Setup

### Backend Configuration

1. **Copy environment variables:**
   ```bash
   cp backend/.env.example backend/.env
   ```

2. **Update backend/.env with required values:**
   ```bash
   # OpenAI configuration
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4-turbo-preview  # or gpt-3.5-turbo

   # Database configuration
   DATABASE_URL=postgresql://username:password@localhost:5432/todo_db

   # Better Auth configuration
   BETTER_AUTH_SECRET=your_better_auth_secret
   NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
   ```

### Install Dependencies

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Install additional dependencies for AI features
pip install openai mcp
```

## Database Setup

Ensure your database is set up with the existing schema from Phase I:

```bash
# Run the existing table creation script
python create_tables.py
```

## Running the Application

### Start the Backend Service

```bash
# Navigate to backend
cd backend

# Start the FastAPI server
uvicorn src.main:app --reload --port 8000
```

The AI Agent endpoint will be available at `http://localhost:8000/api/ai/chat`.

### Using the AI Agent

#### API Endpoint
```
POST /api/ai/chat
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "message": "add buy groceries",
  "conversation_history": []
}
```

#### Sample Requests

1. **Add a task:**
   ```
   User: "add buy groceries"
   Agent: "I've added 'buy groceries' to your task list."
   ```

2. **List tasks:**
   ```
   User: "show my tasks"
   Agent: "Here are your tasks: 1. buy groceries (pending)"
   ```

3. **Complete a task:**
   ```
   User: "mark buy groceries as done"
   Agent: "I've marked 'buy groceries' as completed."
   ```

## MCP Tool Registration

The following MCP tools will be automatically registered when the server starts:

- `add_task`: Creates a new task for the authenticated user
- `list_tasks`: Lists tasks for the authenticated user with optional status filtering
- `complete_task`: Marks a task as completed
- `delete_task`: Removes a task from the user's list
- `update_task`: Modifies task properties

## Frontend Integration

The backend provides an API endpoint compatible with ChatKit frontend integration. The frontend should send authenticated requests to the `/api/ai/chat` endpoint.

## Development Workflow

### Running Tests

```bash
# Run backend tests
pytest tests/ -v

# Run specific AI agent tests
pytest tests/ai/ -v
```

### Local Development

1. Ensure your OpenAI API key is set in the environment
2. Start the backend with hot reloading: `uvicorn src.main:app --reload`
3. Test with sample requests using curl or Postman
4. Verify that all MCP tools execute properly and maintain user isolation

## Troubleshooting

### Common Issues

1. **Authentication errors:**
   - Verify JWT token is valid and properly formatted
   - Check that BETTER_AUTH_SECRET matches between frontend and backend

2. **MCP tools not found:**
   - Ensure the MCP server is properly initialized
   - Verify tool registration in the agent configuration

3. **Database access errors:**
   - Confirm database connection string is correct
   - Verify that the authenticated user can only access their own tasks

### Logging

Enable debug logging to troubleshoot agent behavior:
```bash
# Set logging level in environment
export LOG_LEVEL=DEBUG
```

## Next Steps

1. Integrate with the frontend ChatKit component (Spec-5)
2. Implement conversation history persistence (Spec-5)
3. Add advanced natural language patterns
4. Expand tool capabilities as needed