## Purpose
Define semantic retrieval over embedded knowledge-base chunks.

## Requirements

### Requirement: Retrieval Search API
The system SHALL expose a read-only API endpoint that searches embedded chunks by semantic similarity to a query, and retrieval results SHALL be reusable as citations for chat answers.

#### Scenario: Successful retrieval search
- **WHEN** an authenticated user posts a non-empty query, an existing `knowledge_base_id`, and an optional `top_k` to the retrieval search endpoint
- **THEN** the system embeds the query, searches completed chunk embeddings in that knowledge base, and returns results ordered from most relevant to least relevant.

#### Scenario: Source metadata in results
- **WHEN** retrieval search returns matching chunks
- **THEN** each result includes chunk ID, document ID, document file name, knowledge-base ID, chunk content, page number, chunk index, distance, and relevance score.

#### Scenario: Chat citation reuse
- **WHEN** chat Q&A uses retrieval results as answer context
- **THEN** it can return those same source metadata fields as citations without running a second retrieval query.

### Requirement: Retrieval Request Validation
The system SHALL validate retrieval search requests before calling the embedding provider.

#### Scenario: Missing required fields
- **WHEN** `knowledge_base_id` or `query` is missing
- **THEN** the system returns a dvadmin error envelope and does not call the embedding provider.

#### Scenario: Empty query
- **WHEN** `query` contains only whitespace
- **THEN** the system returns a dvadmin error envelope and does not call the embedding provider.

#### Scenario: Invalid top_k
- **WHEN** `top_k` is less than 1 or greater than the configured maximum
- **THEN** the system returns a dvadmin error envelope explaining the allowed range.

### Requirement: Knowledge Base Scoped Retrieval
The system SHALL only return chunks that belong to the requested knowledge base and have completed embeddings.

#### Scenario: Filtering by knowledge base
- **WHEN** chunks from multiple knowledge bases have embeddings
- **THEN** retrieval search returns only chunks whose document belongs to the requested knowledge base.

#### Scenario: Excluding unavailable embeddings
- **WHEN** chunks are pending, failed, processing, or have a null vector
- **THEN** retrieval search excludes them from the result set.

### Requirement: Retrieval Provider Failure Handling
The system SHALL surface embedding provider failures as API errors without modifying documents or chunks.

#### Scenario: Query embedding failure
- **WHEN** the configured embedding provider fails while embedding the query
- **THEN** the system returns a dvadmin error envelope and leaves stored chunk records unchanged.
