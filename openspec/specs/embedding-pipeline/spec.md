## Purpose
Define how parsed document chunks are embedded after ingestion so they can later participate in retrieval and chat workflows.

## Requirements

### Requirement: Embedding Provider Configuration
The system SHALL configure embedding generation through environment-driven settings for provider, model, vector dimension, batch size, and timeout.

#### Scenario: Loading embedding settings
- **WHEN** the Django backend starts
- **THEN** it can read embedding provider, model, dimension, batch size, and timeout settings from configuration with safe defaults for local development.

#### Scenario: Test embedding provider
- **WHEN** backend tests run embedding tasks
- **THEN** the system can use a deterministic fake embedding provider that returns fixed-dimension vectors without external network access.

### Requirement: Chunk Embedding Generation
The system SHALL generate embeddings for parsed chunks after document parsing completes.

#### Scenario: Embedding parsed chunks
- **WHEN** a document parse task successfully creates `Chunk` records
- **THEN** the system queues or runs embedding generation for those chunks and marks their embedding status as pending or processing.

#### Scenario: Saving generated embeddings
- **WHEN** an embedding provider returns vectors for a batch of chunks
- **THEN** the system validates vector dimensions, saves vectors to the configured vector storage, records the embedding model, and marks chunks as completed.

#### Scenario: Embedding failure
- **WHEN** embedding generation fails for a chunk batch
- **THEN** the system records a failed embedding status and error reason without changing the successful parse job back to failed.

### Requirement: Retryable Embedding Work
The system SHALL allow failed or missing chunk embeddings to be retried without re-uploading or re-parsing the source document.

#### Scenario: Retrying failed embeddings
- **WHEN** an embedding task is requested for chunks with failed or missing embeddings
- **THEN** it only processes eligible chunks and leaves already completed chunk embeddings unchanged.
