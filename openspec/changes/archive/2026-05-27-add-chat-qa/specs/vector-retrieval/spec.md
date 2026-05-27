## MODIFIED Requirements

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
