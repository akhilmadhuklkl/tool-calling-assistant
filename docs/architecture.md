# System Architecture

## Purpose

The Multi-Channel AI Assistant receives messages from supported social platforms,
processes them through one shared assistant workflow, and sends the response back
through the platform where the conversation started.

## High-level flow

```text
WhatsApp ───────┐
Instagram ──────┼──> Webhook/API Layer
LinkedIn ───────┘             │
                              ▼
                    Message Normalization
                              │
                              ▼
                    Assistant Orchestrator
                       │              │
                       │              └──> Conversation History
                       ▼
                    AI Model
                       │
                       ├── No tool needed ──> Final response
                       │
                       └── Tool request
                              │
                              ▼
                    Schema Validation
                              │
                              ▼
                    Tool Registry/Execution
                              │
                              ▼
                    Tool Result → AI Model
                              │
                              ▼
                    Response Formatting
                              │
                              ▼
                    Original Platform Adapter
```

## Main components

### Channel adapters

Each platform adapter translates platform-specific webhook payloads into a
common internal message format and translates the assistant response back into
the platform's API format.

Initial adapters:

- WhatsApp Business Cloud API
- Instagram Messaging API
- LinkedIn APIs available to the approved application

### Webhook/API layer

The API layer handles:

- Webhook verification
- Signature validation
- Request parsing
- Duplicate-event protection
- Dispatching messages to the correct adapter

### Message normalization

All supported channels are converted into a common representation:

```text
Message {
  platform
  external_message_id
  conversation_id
  sender_id
  text
  received_at
}
```

This keeps the assistant logic independent of any specific social platform.

### Assistant orchestrator

The orchestrator owns the conversation workflow:

1. Accept a normalized message.
2. Load relevant conversation history.
3. Send the message and available tools to the AI model.
4. Validate any requested tool call.
5. Execute the tool.
6. Send the result back to the model.
7. Stop after a maximum of five steps.
8. Return a final response.

### Tool registry

Tools are registered with:

- A stable name
- A description
- A JSON schema
- A validated execution function
- Structured success and error results

Initial internal tools will be implemented as safe mock tools for document
search, GitHub actions, and task management.

### Observability

Every request will record:

- Platform
- Conversation identifier
- Selected tool
- Validated arguments
- Tool result status
- Execution duration
- Number of assistant steps
- Error details when applicable

Secrets and access tokens must never be written to logs.

### Application composition

`app.main.create_app()` registers the API routers and accepts optional WhatsApp
and Instagram processing services. This keeps external service wiring explicit
and testable while the default module-level `app` remains available for local
development. The application lifespan closes configured channel services during
shutdown, and safely closes a shared service only once when it is registered in
more than one channel slot.

## Security boundaries

- Only official platform APIs will be used.
- Webhook signatures will be verified before processing.
- Tool arguments will be validated before execution.
- Agent loops will be capped at five steps.
- API credentials will be loaded from environment variables.
- Unsupported platform capabilities will return a clear message.
- Deployment is intentionally outside the current project phase.
