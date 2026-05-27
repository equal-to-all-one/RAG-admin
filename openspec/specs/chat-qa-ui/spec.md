## Purpose
Define the frontend Q&A experience for cited knowledge-base chat.

## Requirements

### Requirement: Dashboard Chat Q&A
The frontend SHALL provide a Q&A interface for the currently opened knowledge base.

#### Scenario: Asking a question
- **WHEN** a user enters a non-empty question and submits it from the dashboard Q&A tab
- **THEN** the frontend posts to `/api/chat/ask/` with the current `knowledge_base_id`, question, optional conversation ID, and top-k value.

#### Scenario: Rendering an answer
- **WHEN** the chat ask endpoint returns successfully
- **THEN** the frontend appends the user question and assistant answer to the message list and keeps the returned conversation ID for follow-up questions.

### Requirement: Citation Display
The frontend SHALL display citations returned by the chat ask endpoint.

#### Scenario: Showing cited sources
- **WHEN** an assistant answer includes citations
- **THEN** the frontend shows source cards containing file name, score, chunk index, page number when available, and chunk content.

#### Scenario: No cited sources
- **WHEN** an assistant answer has no citations
- **THEN** the frontend displays the answer without source cards and keeps the chat usable.

### Requirement: Chat UI States
The frontend SHALL handle chat loading, validation, error, and reset states.

#### Scenario: Missing knowledge base
- **WHEN** the dashboard does not have a current knowledge-base ID
- **THEN** the chat input is disabled and the user is prompted to open a knowledge base first.

#### Scenario: Request failure
- **WHEN** the chat ask request fails
- **THEN** the frontend shows an error message and preserves existing chat messages.

#### Scenario: Starting a new conversation
- **WHEN** the user clicks reset
- **THEN** the frontend clears messages and removes the current conversation ID.
