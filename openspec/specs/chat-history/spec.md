## Purpose
Define persisted conversation and message history for knowledge-base Q&A.

## Requirements

### Requirement: Conversation Persistence
The system SHALL persist chat conversations scoped to a knowledge base.

#### Scenario: Creating a conversation during ask
- **WHEN** a chat ask request does not provide a conversation ID
- **THEN** the system creates a new conversation linked to the requested knowledge base and request user.

#### Scenario: Continuing a conversation
- **WHEN** a chat ask request provides an existing conversation ID for the same knowledge base
- **THEN** the system appends the user and assistant messages to that conversation.

### Requirement: Message Persistence
The system SHALL persist user and assistant messages for each chat ask request.

#### Scenario: Successful message pair
- **WHEN** a chat answer succeeds
- **THEN** the system stores the user question and assistant answer with citations, provider, model, and completed status.

#### Scenario: Failed assistant message
- **WHEN** answer generation fails after the user message is stored
- **THEN** the system stores an assistant message with failed status and the error reason.
