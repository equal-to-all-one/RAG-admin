## Why

Document ingestion now produces searchable text chunks, but the system does not yet generate embeddings or provide a durable vector storage strategy. To move from document management toward retrieval and chat, we need an embedding pipeline and an explicit decision on whether to keep JSON vectors temporarily or migrate to pgvector.

## What Changes

- Introduce an embedding generation pipeline for parsed `Chunk` records.
- Add embedding job state and error visibility so failures do not hide behind completed parsing.
- Decide vector storage strategy for retrieval:
  - Use pgvector as the target storage because Docker already provisions `pgvector/pgvector:pg15`.
  - Keep the existing JSONField only as a compatibility/migration bridge, not the long-term retrieval index.
- Add configuration for embedding provider, model name, vector dimension, batch size, and timeout.
- Prepare the next retrieval step by ensuring chunks have searchable vectors and document metadata.

## Capabilities

### New Capabilities
- `embedding-pipeline`: Generate and track embeddings for chunks after document parsing.
- `vector-storage`: Store chunk embeddings in a retrieval-ready vector column backed by pgvector.

### Modified Capabilities
- `document-models`: Chunk storage must support vector embeddings and embedding lifecycle metadata.
- `async-doc-processing`: Parsing completion must trigger or prepare embedding generation.
- `postgres-integration`: PostgreSQL runtime must enable pgvector for vector search.

## Impact

- **Backend models/migrations**: Chunk vector storage and embedding metadata.
- **Backend tasks**: New embedding task or parser-to-embedding task handoff.
- **Configuration**: Embedding provider/model/dimension/batch settings.
- **Docker/Postgres**: Enable pgvector extension in the database.
- **Future retrieval**: Provides the storage foundation for similarity search endpoints.
