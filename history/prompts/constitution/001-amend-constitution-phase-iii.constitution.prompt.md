---
id: 001
title: Amend constitution for Phase III AI Chatbot
stage: constitution
date: 2026-02-04
surface: agent
model: claude-sonnet-4-5-20250929
feature: Phase III AI Chatbot with MCP
branch: main
user: TLS
command: /sp.constitution
labels: ["constitution", "ai-chatbot", "mcp", "phase-iii"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
 - .specify/templates/plan-template.md
 - .specify/templates/spec-template.md
 - .specify/templates/tasks-template.md
tests:
 - null
---

## Prompt

```text
/sp.constitution

Project: Todo Full-Stack Web Application — Phase III (AI Chatbot with MCP)

This constitution extends Phase I (Core CRUD) and Phase II (Auth & Security) to
define standards for AI-native, tool-using, stateless conversational systems.

Core principles:
- AI-native architecture (agents reason, tools act, state persists externally)
- Strict separation of intelligence, orchestration, and presentation layers
- Stateless server design (all conversational state stored in database)
- Deterministic tool execution (AI may reason freely but actions are constrained)
- Security-first agent execution (auth enforced before any tool invocation)
- Spec-driven agent behavior (no implicit or emergent side effects)

Key standards:
- All AI actions must be executed exclusively via MCP tools
- MCP tools must be deterministic, stateless, and database-backed
- Agents may NOT directly mutate database state
- Every tool invocation must be logged and traceable
- Conversation history must be persisted and reconstructable
- AI responses must reflect executed tool outcomes (no hallucinated actions)
- All chat interactions require authenticated user context
- User isolation enforced at AI, MCP, and database layers

Architecture standards:
- Frontend: OpenAI ChatKit (UI only, no AI logic)
- Backend: FastAPI (stateless request handling)
- AI Layer: OpenAI Agents SDK (Agent + Runner)
- Tool Layer: Official MCP SDK
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT-based)

State management rules:
- Server holds no in-memory conversation state between requests
- Conversation context reconstructed from database on every request
- Messages stored with role separation (user / assistant)
- MCP tools store all task mutations in database
- System must resume conversations after server restart

Security constraints:
- All chat endpoints require valid JWT token
- User identity must be validated before agent execution
- MCP tools must validate user_id before performing any action
- AI may only access resources belonging to authenticated user
- Invalid or unauthorized tool calls must be rejected safely

Quality & behavior standards:
- Natural language commands must map to explicit tool calls
- Agent must confirm all successful actions in friendly language
- Errors must be handled gracefully and explained to user
- Task ambiguity must trigger clarification, not assumptions
- Multiple tool calls per message allowed when required

Development constraints:
- Use Agentic Dev Stack workflow only:
  Write spec → Generate plan → Break into tasks → Implement via Claude Code
- No manual coding or ad-hoc logic
- Specs must be completed and validated sequentially
- MCP tools and agent behavior must be specified before implementation

Success criteria:
- Users can fully manage tasks via natural language
- AI actions are transparent, traceable, and correct
- Conversations persist and resume reliably
- System remains stateless and horizontally scalable
- Project passes AI behavior, security, and architecture revi
```

## Response snapshot

Updated the project constitution to extend it for Phase III (AI Chatbot with MCP). The constitution now includes AI-native architecture principles covering:
- AI-native architecture where agents reason, tools act, and state persists externally
- Stateless design with all conversational state stored in database
- Deterministic tool execution where AI may reason freely but actions are constrained
- Security-first agent execution with authentication enforced before any tool invocation
- Spec-driven agent behavior with no implicit or emergent side effects

Updated version from 1.1.0 to 1.2.0 to reflect the addition of AI/Agent principles. Also updated dependent templates (plan, spec, tasks) to align with the new constitution requirements.

## Outcome

- ✅ Impact: Extended constitution to support Phase III AI Chatbot with MCP requirements
- 🧪 Tests: No tests required for constitution update
- 📁 Files: Updated .specify/memory/constitution.md and 3 template files
- 🔁 Next prompts: Continue with Phase III implementation following updated constitution
- 🧠 Reflection: Constitution now properly supports AI-native, tool-using, stateless conversational systems

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin Phase III implementation