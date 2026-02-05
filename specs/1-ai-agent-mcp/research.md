# Research: AI Agent & MCP Tooling (Todo AI Chatbot)

**Date**: 2026-02-04
**Feature**: AI Agent & MCP Tooling (Todo AI Chatbot)
**Branch**: 1-ai-agent-mcp

## Overview

This document captures the research findings for implementing an AI-powered todo management system using OpenAI Agents SDK and MCP (Model Context Protocol) tools. The research focuses on technical feasibility, best practices, and architectural considerations.

## Technology Research

### OpenAI Agents SDK

**Decision**: Use OpenAI Agents SDK for AI agent implementation
**Rationale**: Provides a robust framework for creating AI agents that can use tools to perform actions. Well-documented and integrates well with OpenAI's models.
**Alternatives considered**:
- LangChain: More complex for this use case, though more flexible
- Custom implementation: Would require significant development effort

### MCP (Model Context Protocol) SDK

**Decision**: Implement MCP server using Official MCP SDK
**Rationale**: MCP provides a standardized way for AI agents to interact with external tools. Official SDK ensures compatibility and proper implementation.
**Alternatives considered**:
- Function calling: Built into OpenAI API but less standardized
- Custom tool protocol: Would require custom implementation

### FastAPI Backend

**Decision**: Use FastAPI for the backend service
**Rationale**: FastAPI provides excellent support for async operations, automatic API documentation, and seamless integration with Python AI libraries.
**Alternatives considered**:
- Flask: Less modern and lacks async support
- Django: Overkill for this API-only use case

### Database Integration

**Decision**: Use existing SQLModel with Neon PostgreSQL
**Rationale**: Already established in the codebase from previous phases, providing consistency and leveraging existing models.
**Alternatives considered**:
- Direct SQLAlchemy: Would abandon existing SQLModel patterns
- MongoDB: Would require changing the entire data layer

## Architecture Patterns

### Stateless Agent Design

**Decision**: Implement stateless agent execution per request
**Rationale**: Aligns with constitution requirements and simplifies scaling. Conversation state will be managed separately as per Spec-5.
**Alternatives considered**:
- Stateful agents: Would complicate horizontal scaling
- Session-based state: Would violate stateless design principle

### Tool Authorization

**Decision**: Validate user_id in each MCP tool
**Rationale**: Ensures security at the tool level, preventing unauthorized access to user data.
**Alternatives considered**:
- Authorization at agent level: Could be bypassed if agent logic is compromised
- Database-level row security: Would be harder to implement and debug

## Implementation Considerations

### Error Handling Strategy

**Decision**: Convert tool errors to user-friendly responses
**Rationale**: Maintains good UX while preserving error information for debugging.
**Approach**: Wrap tool calls in try-catch blocks and return appropriate messages to the agent.

### Multi-Tool Call Support

**Decision**: Allow multiple tool calls per agent run
**Rationale**: Enables complex operations like "list tasks and delete the first one" in a single interaction.
**Approach**: Configure agent with appropriate tool calling behavior.

## Security Considerations

### Authentication Flow

**Decision**: Validate JWT token before agent execution
**Rationale**: Prevents unauthorized access to AI agent functionality.
**Implementation**: Use existing Better Auth integration from Phase II.

### Task Ownership Enforcement

**Decision**: Validate task ownership in each tool
**Rationale**: Prevents users from accessing or modifying other users' tasks.
**Implementation**: Add user_id filter to all database queries in MCP tools.

## Potential Challenges

### Rate Limiting

Consider implementing rate limiting to prevent abuse of the AI agent functionality.

### Tool Timeout Management

Implement timeout handling for MCP tools to prevent hanging requests.

### Context Window Management

Monitor token usage to ensure agent conversations don't exceed context window limits.

## Dependencies

- openai (Agents SDK)
- mcp (Model Context Protocol SDK)
- fastapi
- sqlmodel
- psycopg2-binary (PostgreSQL adapter)

## Conclusion

The proposed architecture is technically feasible and aligns with the project's constitutional requirements. The use of OpenAI Agents SDK with MCP tools provides a clean separation between AI reasoning and action execution, supporting the stateless, secure design required by the constitution.