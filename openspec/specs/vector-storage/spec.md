## Purpose
Define the database storage contract for retrieval-ready chunk vectors.

## Requirements

### Requirement: pgvector-backed Chunk Embeddings
The system SHALL store retrieval-ready chunk embeddings in PostgreSQL using pgvector.

#### Scenario: Enabling vector extension
- **WHEN** migrations are applied to PostgreSQL
- **THEN** the database has the `vector` extension enabled before vector columns or indexes are required.

#### Scenario: Storing chunk vectors
- **WHEN** embedding generation completes for a chunk
- **THEN** the chunk embedding is stored in a pgvector-compatible column with the configured dimension.

#### Scenario: JSON embedding compatibility
- **WHEN** the existing JSON embedding field remains present during migration
- **THEN** the code treats it as compatibility storage only and uses the pgvector column as the retrieval source of truth.

### Requirement: Retrieval-ready Vector Indexing
The system SHALL prepare chunk vector storage for future similarity search and support exact pgvector similarity ordering before approximate indexes are introduced.

#### Scenario: Index strategy is documented
- **WHEN** vector storage is added
- **THEN** the migration or design documents identify the planned pgvector index strategy and distance metric, even if index creation is deferred until enough data exists.

#### Scenario: Exact vector ordering
- **WHEN** retrieval search runs against stored chunk embeddings
- **THEN** PostgreSQL orders eligible chunks by cosine distance from the query vector and returns the nearest chunks first.
