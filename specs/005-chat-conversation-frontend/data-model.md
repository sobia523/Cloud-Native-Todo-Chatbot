# Data Model: Chat API, Conversation State & Frontend UI

**Date**: 2026-02-04
**Feature**: Chat API, Conversation State & Frontend UI
**Branch**: 005-chat-conversation-frontend

## Overview

This document defines the data model for the Chat API and Conversation State feature. The model extends existing user entities with new Conversation and Message entities to support persistent chat history while maintaining proper user isolation.

## Existing Entities (from Phase I)

### User Entity
- **id**: UUID (Primary Key)
- **email**: String (Unique, Required)
- **name**: String (Required)
- **created_at**: DateTime
- **updated_at**: DateTime

## New Entities (for Chat API & Conversation State)

### Conversation Entity
- **id**: Integer (Primary Key, Auto-increment)
- **user_id**: UUID (Foreign Key to User, Required)
- **created_at**: DateTime (Default: current timestamp)
- **updated_at**: DateTime (Default: current timestamp)

**Relationships**:
- One-to-Many: User → Conversations
- One-to-Many: Conversation → Messages

### Message Entity
- **id**: Integer (Primary Key, Auto-increment)
- **user_id**: UUID (Foreign Key to User, Required)
- **conversation_id**: Integer (Foreign Key to Conversation, Required)
- **role**: String (Enum: "user" | "assistant", Required)
- **content**: Text (Required)
- **tool_calls**: JSON (Optional, for tool invocation metadata)
- **created_at**: DateTime (Default: current timestamp)

**Relationships**:
- Many-to-One: Message → Conversation
- Many-to-One: Message → User

## Database Schema Design

### Indexes
- **conversations.user_id**: B-tree index for fast user-specific queries
- **messages.conversation_id**: B-tree index for fast conversation history retrieval
- **messages.user_id**: B-tree index for user isolation validation
- **messages.created_at**: B-tree index for chronological ordering

### Constraints
- **Foreign Key**: messages.conversation_id → conversations.id
- **Foreign Key**: messages.user_id → users.id
- **Check**: messages.role IN ('user', 'assistant')
- **Not Null**: All required fields

## Validation Rules

### From Functional Requirements
- **FR-011**: All chat requests must validate authenticated user_id
- **FR-013**: User isolation enforced - users can only access their own conversations
- **FR-004**: All messages must be persisted reliably in database
- **FR-009**: Conversation message history must be retrievable in chronological order

### Business Logic Validation
- Users can only operate on conversations they own (enforced by user_id validation)
- Message content must not be empty
- Role values must be one of the allowed enum values ("user", "assistant")
- Conversation ownership is validated in all operations

## State Transitions

### Message Creation
- **user** → **assistant**: When user sends message → AI responds
- **assistant** → **user**: When AI responds → User sends follow-up

## API Contract Considerations

The conversation and message models will support the following API patterns:
- GET /api/users/{user_id}/conversations - List user's conversations
- GET /api/conversations/{conversation_id}/messages - Get conversation history
- POST /api/{user_id}/chat - Create new message in conversation context

## Performance Considerations

- Pagination support for long conversation histories
- Efficient retrieval of recent conversations
- Proper indexing for user-specific queries
- Caching strategy for frequently accessed conversations (future enhancement)

## Security Considerations

- Row-level security enforced via user_id validation
- All database queries include user_id filters
- Conversation access limited to owning user
- Message history only accessible to conversation owner