<!-- SYNC IMPACT REPORT
Version change: 1.1.0 → 1.2.0
Modified principles:
- Principle 1: Spec-driven development (all implementation must follow approved specs)
- Principle 2: Zero manual coding (all code generated via Claude Code)
- Principle 3: Security-by-design (authentication and user isolation enforced at every layer)
- Principle 4: Deterministic behavior (repeatable builds and predictable outputs)
- Principle 5: Clear separation of concerns (frontend, backend, auth, data)
- Principle 6: AI-native architecture (agents reason, tools act, state persists externally)
- Principle 7: Stateless design (all conversational state stored in database)
- Principle 8: Deterministic tool execution (AI may reason freely but actions are constrained)
- Principle 9: Security-first agent execution (auth enforced before any tool invocation)
- Principle 10: Spec-driven agent behavior (no implicit or emergent side effects)
Added sections: Key Standards for AI/Agents, Technology Constraints for AI Stack, Development Constraints for MCP, Security Constraints for Agent Execution, Quality Standards for AI Behavior
Removed sections: None
Templates requiring updates: ✅ All updated
Follow-up TODOs: None
-->
# Todo Full-Stack Web Application Constitution

## Core Principles

### Spec-Driven Development
All implementation must follow approved specs. Every feature must be traceable to a written spec requirement. All API endpoints must be explicitly defined before implementation.

### Zero Manual Coding
All code generated via Claude Code. No direct/manual code edits allowed. Each spec implemented independently and validated before moving forward.

### Security-by-Design
Authentication and user isolation enforced at every layer. Authentication required for all task-related operations. Task ownership enforced on every database query. JWT verification must occur on every protected request.

### Deterministic Behavior
Repeatable builds and predictable outputs. Environment-based configuration (no secrets hardcoded). REST API must follow HTTP status code conventions.

### Clear Separation of Concerns
Frontend, backend, auth, and data layers must remain decoupled via REST APIs. Backend and frontend must remain decoupled via REST APIs.

### AI-Native Architecture
AI-native architecture where agents reason, tools act, and state persists externally. Strict separation of intelligence, orchestration, and presentation layers. Agents may NOT directly mutate database state.

### Stateless Design
Stateless server design where all conversational state is stored in database. Server holds no in-memory conversation state between requests. Conversation context must be reconstructed from database on every request. System must resume conversations after server restart.

### Deterministic Tool Execution
Deterministic tool execution where AI may reason freely but actions are constrained. All AI actions must be executed exclusively via MCP tools. MCP tools must be deterministic, stateless, and database-backed.

### Security-First Agent Execution
Security-first agent execution where authentication is enforced before any tool invocation. All chat endpoints require valid JWT token. User identity must be validated before agent execution. MCP tools must validate user_id before performing any action.

### Spec-Driven Agent Behavior
Spec-driven agent behavior with no implicit or emergent side effects. AI may only access resources belonging to authenticated user. Invalid or unauthorized tool calls must be rejected safely.

## Key Standards

- Every feature must be traceable to a written spec requirement
- All API endpoints must be explicitly defined before implementation
- Authentication required for all task-related operations
- Task ownership enforced on every database query
- JWT verification must occur on every protected request
- Environment-based configuration (no secrets hardcoded)
- REST API must follow HTTP status code conventions
- All AI actions must be executed exclusively via MCP tools
- Every tool invocation must be logged and traceable
- Conversation history must be persisted and reconstructable
- AI responses must reflect executed tool outcomes (no hallucinated actions)
- All chat interactions require authenticated user context
- User isolation enforced at AI, MCP, and database layers
- Natural language commands must map to explicit tool calls
- Agent must confirm all successful actions in friendly language
- Errors must be handled gracefully and explained to user
- Task ambiguity must trigger clarification, not assumptions

## Technology Constraints

- Frontend: Next.js 16+ (App Router)
- Backend: Python FastAPI (stateless request handling)
- AI Layer: OpenAI Agents SDK (Agent + Runner)
- Tool Layer: Official MCP SDK
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT-based)
- Spec system: Spec-Kit Plus

## Development Constraints

- Use Agentic Dev Stack workflow only: Write spec → Generate plan → Break into tasks → Implement via Claude Code
- No direct/manual code edits allowed
- Each spec implemented independently and validated before moving forward
- Backend and frontend must remain decoupled via REST APIs
- Shared JWT secret must be provided via environment variable (BETTER_AUTH_SECRET)
- All AI actions must be executed exclusively via MCP tools
- MCP tools must be deterministic, stateless, and database-backed
- Agents may NOT directly mutate database state
- Multiple tool calls per message allowed when required

## Security Constraints

- All API endpoints require a valid JWT token after authentication is enabled
- Requests without valid tokens must return 401 Unauthorized
- Users may only access and modify their own tasks
- JWT tokens must be verified using signature and expiration checks
- No shared database sessions between frontend and backend
- All chat endpoints require valid JWT token
- User identity must be validated before agent execution
- MCP tools must validate user_id before performing any action
- AI may only access resources belonging to authenticated user
- Invalid or unauthorized tool calls must be rejected safely

## Quality Standards

- Code must be production-ready and readable
- Clear error handling and descriptive error responses
- Consistent naming conventions across layers
- Database schema must support multi-user isolation
- Natural language commands must map to explicit tool calls
- Agent must confirm all successful actions in friendly language
- Errors must be handled gracefully and explained to user
- Task ambiguity must trigger clarification, not assumptions
- Messages stored with role separation (user / assistant)
- MCP tools store all task mutations in database
- System must resume conversations after server restart

## Governance

All implementation must follow the Agentic Dev Stack workflow: Write spec → Generate plan → Break into tasks → Implement via Claude Code. Every change must be traceable to a spec requirement. All code generation must use Claude Code agents as specified in the technology stack. Compliance with security constraints is mandatory for all API endpoints and database operations. All AI actions must be executed exclusively via MCP tools with proper authentication and authorization checks. Conversation state must be stored in the database with strict user isolation enforced at AI, MCP, and database layers.

**Version**: 1.2.0 | **Ratified**: 2026-01-17 | **Last Amended**: 2026-02-04