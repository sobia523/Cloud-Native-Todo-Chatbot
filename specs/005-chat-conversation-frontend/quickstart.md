# Quickstart Guide: Chat API, Conversation State & Frontend UI

**Date**: 2026-02-04
**Feature**: Chat API, Conversation State & Frontend UI
**Branch**: 005-chat-conversation-frontend

## Overview

This quickstart guide provides the essential information to set up and run the Chat API with persistent conversation state and ChatKit-based frontend UI. This feature enables natural language interaction with your todo list through a stateless chat API that integrates with the AI agent backend.

## Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key
- MCP SDK
- PostgreSQL database (Neon Serverless)
- Better Auth JWT secret

## Backend Setup

### Environment Configuration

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
```

### Database Setup

Ensure your database is set up with the new conversation schema:

```bash
# Run the existing table creation script
python create_tables.py
```

## Running the Backend Service

```bash
# Navigate to backend
cd backend

# Start the FastAPI server
uvicorn src.main:app --reload --port 8000
```

The Chat API endpoint will be available at `http://localhost:8000/api/{user_id}/chat`.

## Frontend Setup

### Environment Configuration

1. **Update frontend/.env.local with required values:**
   ```bash
   NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
   NEXT_PUBLIC_CHATKIT_API_URL=http://localhost:8000
   ```

### Install Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install
```

### Running the Frontend

```bash
# Navigate to frontend
cd frontend

# Start the Next.js development server
npm run dev
```

The chat UI will be available at `http://localhost:3000/chat`.

## Using the Chat API

### Chat Endpoint
```
POST /api/{user_id}/chat
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "message": "add buy groceries",
  "conversation_id": 123  // Optional, creates new conversation if omitted
}
```

### Sample Requests

1. **Starting a new conversation:**
   ```
   POST /api/uuid-string/chat
   {
     "message": "add buy groceries"
   }
   Response: {
     "response": "I've added 'buy groceries' to your task list.",
     "conversation_id": 123,
     "tool_calls": [...]
   }
   ```

2. **Continuing an existing conversation:**
   ```
   POST /api/uuid-string/chat
   {
     "message": "show my tasks",
     "conversation_id": 123
   }
   Response: {
     "response": "Here are your tasks...",
     "conversation_id": 123,
     "tool_calls": [...]
   }
   ```

## Frontend Integration

The ChatKit-based UI is integrated with the backend chat API. The frontend handles:

- JWT token attachment to chat requests
- Real-time response display
- Loading state indicators
- Error handling and display
- Conversation history persistence

## Development Workflow

### Running Tests

```bash
# Run backend tests
cd backend
pytest tests/ -v

# Run frontend tests
cd frontend
npm test
```

### Local Development

1. Ensure your OpenAI API key is set in the environment
2. Start the backend with hot reloading: `uvicorn src.main:app --reload`
3. Start the frontend: `npm run dev`
4. Test chat interactions through the UI or API directly
5. Verify that conversation state persists correctly in the database

## Troubleshooting

### Common Issues

1. **Authentication errors:**
   - Verify JWT token is valid and properly formatted
   - Check that BETTER_AUTH_SECRET matches between frontend and backend

2. **Conversation access errors:**
   - Confirm that user_id in path matches authenticated user
   - Verify user isolation is working correctly

3. **Database access errors:**
   - Confirm database connection string is correct
   - Verify that users can only access their own conversations

### Logging

Enable debug logging to troubleshoot conversation flow:
```bash
# Set logging level in environment
export LOG_LEVEL=DEBUG
```

## Next Steps

1. Integrate with the existing task management features
2. Add advanced conversation features (summarization, search)
3. Enhance the ChatKit UI with additional features
4. Implement conversation analytics and insights