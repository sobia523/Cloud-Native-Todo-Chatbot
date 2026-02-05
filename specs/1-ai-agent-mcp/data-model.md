# Data Model: AI Agent & MCP Tooling (Todo AI Chatbot)

**Date**: 2026-02-04
**Feature**: AI Agent & MCP Tooling (Todo AI Chatbot)
**Branch**: 1-ai-agent-mcp

## Overview

This document defines the data model for the AI Agent & MCP Tooling feature. The model leverages existing task entities while adding AI-specific components for agent operation tracking.

## Existing Entities (from Phase I)

### Task Entity
- **id**: UUID (Primary Key)
- **title**: String (Required)
- **description**: String (Optional)
- **status**: Enum (pending, completed)
- **user_id**: UUID (Foreign Key to User)
- **created_at**: DateTime
- **updated_at**: DateTime

### User Entity
- **id**: UUID (Primary Key)
- **email**: String (Unique, Required)
- **name**: String (Required)
- **created_at**: DateTime
- **updated_at**: DateTime

## New Entities (for AI Agent & MCP)

### Agent Session (to be implemented in Spec-5)
- **id**: UUID (Primary Key)
- **user_id**: UUID (Foreign Key to User)
- **created_at**: DateTime
- **updated_at**: DateTime

### Agent Message (to be implemented in Spec-5)
- **id**: UUID (Primary Key)
- **session_id**: UUID (Foreign Key to Agent Session)
- **role**: Enum (user, assistant)
- **content**: Text (Required)
- **tool_calls**: JSON (Optional, for tool invocation metadata)
- **created_at**: DateTime

## MCP Tool Input/Output Schemas

### add_task Tool
**Input Schema:**
- **title**: String (Required)
- **description**: String (Optional)
- **user_id**: UUID (Required, validated from JWT)

**Output Schema:**
- **success**: Boolean
- **task_id**: UUID (On success)
- **error**: String (On failure)

### list_tasks Tool
**Input Schema:**
- **status_filter**: String (Optional, "all", "pending", "completed")
- **user_id**: UUID (Required, validated from JWT)

**Output Schema:**
- **success**: Boolean
- **tasks**: Array of task objects with id, title, status
- **error**: String (On failure)

### complete_task Tool
**Input Schema:**
- **task_id**: UUID (Required)
- **user_id**: UUID (Required, validated from JWT)

**Output Schema:**
- **success**: Boolean
- **message**: String (Confirmation message)
- **error**: String (On failure)

### delete_task Tool
**Input Schema:**
- **task_id**: UUID (Required)
- **user_id**: UUID (Required, validated from JWT)

**Output Schema:**
- **success**: Boolean
- **message**: String (Confirmation message)
- **error**: String (On failure)

### update_task Tool
**Input Schema:**
- **task_id**: UUID (Required)
- **title**: String (Optional)
- **description**: String (Optional)
- **status**: String (Optional)
- **user_id**: UUID (Required, validated from JWT)

**Output Schema:**
- **success**: Boolean
- **message**: String (Confirmation message)
- **error**: String (On failure)

## Validation Rules

### From Functional Requirements
- **FR-011**: All MCP tools must validate authenticated user_id
- **FR-012**: All task changes must be persisted via SQLModel
- **FR-013**: All tools must return structured outputs
- **FR-009**: AI agents must not directly mutate database state

### Business Logic Validation
- Users can only operate on tasks they own (enforced by user_id validation)
- Task titles must not be empty
- Status values must be one of the allowed enum values
- Task ownership is validated in all operations

## Relationships

### Task to User
- **One-to-Many**: One User can have many Tasks
- **Constraint**: Foreign key relationship with cascade options as needed

## State Transitions

### Task Status Transitions
- **pending** → **completed**: When complete_task tool is called
- **completed** → **pending**: When update_task tool changes status back
- **any** → **deleted**: When delete_task tool is called (record deletion)

## API Contract Considerations

The MCP tools will be exposed through the MCP server, with the following characteristics:
- Stateless operation
- Deterministic outputs
- Structured error handling
- User isolation enforced at the tool level