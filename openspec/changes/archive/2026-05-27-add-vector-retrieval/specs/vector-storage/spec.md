## MODIFIED Requirements

### Requirement: Retrieval-ready Vector Indexing
The system SHALL prepare chunk vector storage for future similarity search and support exact pgvector similarity ordering before approximate indexes are introduced.

#### Scenario: Index strategy is documented
- **WHEN** vector storage is added
- **THEN** the migration or design documents identify the planned pgvector index strategy and distance metric, even if index creation is deferred until enough data exists.

#### Scenario: Exact vector ordering
- **WHEN** retrieval search runs against stored chunk embeddings
- **THEN** PostgreSQL orders eligible chunks by cosine distance from the query vector and returns the nearest chunks first.
