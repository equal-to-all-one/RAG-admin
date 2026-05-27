## Why

Document ingestion now produces pgvector-backed chunk embeddings, but there is no way to query those vectors. Retrieval is the next required step before chat or cited Q&A can use uploaded knowledge-base documents.

## What Changes

- Add a backend vector retrieval/search endpoint that embeds a query and returns the most similar completed chunks.
- Scope retrieval by knowledge base so users search only the intended corpus.
- Return document and chunk source metadata with similarity scores for future citation display.
- Use the existing embedding provider abstraction for query embeddings.
- Add tests that verify ranking, filtering, validation, and empty-result behavior without external network access.
- Document the final retrieval endpoint contract.

## Capabilities

### New Capabilities
- `vector-retrieval`: Query embedding generation and pgvector similarity search over completed chunk embeddings.

### Modified Capabilities
- `vector-storage`: Stored chunk vectors must be queryable with a documented distance metric and result ordering contract.

## Impact

- **Backend APIs**: New retrieval endpoint under the canonical `/api/` route tree.
- **Backend services**: Query embedding helper/retrieval logic using existing provider configuration.
- **Database**: pgvector similarity search over `Chunk.embedding_vector`; index creation may remain deferred until corpus size requires it.
- **Tests**: Backend tests for retrieval request validation, knowledge-base filtering, and result ordering.
- **Docs/OpenSpec**: API endpoint contract and spec updates for retrieval behavior.
