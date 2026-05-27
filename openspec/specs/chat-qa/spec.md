## Purpose
Define grounded question answering over retrieved knowledge-base chunks.

## Requirements

### Requirement: Grounded Chat Ask API
The system SHALL expose an authenticated API endpoint that answers user questions using retrieved knowledge-base chunks.

#### Scenario: Successful grounded answer
- **WHEN** an authenticated user posts an existing `knowledge_base_id`, a non-empty `question`, and optional `top_k`
- **THEN** the system retrieves relevant chunks, calls the configured chat provider, and returns an answer with citations.

#### Scenario: Empty retrieval context
- **WHEN** no completed chunk embeddings are available for the requested knowledge base
- **THEN** the system returns a successful response explaining that there is not enough document context and returns an empty citations array.

### Requirement: DashScope Qwen Chat Provider
The system SHALL support DashScope Qwen as the configured LLM provider for answer generation.

#### Scenario: Loading chat provider settings
- **WHEN** the Django backend starts
- **THEN** it can read chat provider, API key, base URL, model, temperature, maximum token, and timeout settings from configuration.

#### Scenario: Provider failure
- **WHEN** the chat provider fails while generating an answer
- **THEN** the system returns a dvadmin error envelope and records the user message and failed assistant message state.

### Requirement: Cited Answer Contract
The system SHALL return citations based on retrieval source metadata.

#### Scenario: Citation payload
- **WHEN** a chat answer is generated from retrieved chunks
- **THEN** each citation includes chunk ID, document ID, document file name, knowledge-base ID, content, page number, chunk index, distance, and score.
