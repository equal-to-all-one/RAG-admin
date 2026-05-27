## Overview

The embedding pipeline should run after text parsing creates `Chunk` rows. Parsing and embedding are related but distinct phases: parsing extracts text and creates chunks; embedding turns chunks into vectors and marks them searchable. This separation makes failures easier to diagnose and lets failed embeddings be retried without re-uploading or re-parsing the document.

## Storage Decision

Use pgvector as the long-term storage target.

Rationale:
- Docker already uses `pgvector/pgvector:pg15`, so the runtime is aligned with vector search.
- Similarity search over JSON arrays is not a practical retrieval foundation.
- pgvector keeps retrieval inside PostgreSQL and avoids introducing a second vector database before the core RAG loop exists.

Migration approach:
- Add a pgvector-backed embedding column to `Chunk`.
- Preserve the existing `embedding` JSONField temporarily if needed for compatibility during migration.
- Add an explicit vector dimension setting and validate generated vectors before saving.
- Create the PostgreSQL `vector` extension during migration.

## Pipeline Design

1. `process_document_async` continues to parse files and bulk-create chunks.
2. After chunks are saved, enqueue an embedding task for the document or chunk batch.
3. Embedding task loads chunks without vectors or with failed embedding state.
4. Task calls the configured embedding provider in batches.
5. Task saves vectors and updates embedding metadata/status.
6. Failures are recorded without changing the parse job back from completed.

## Configuration

Add settings/env-driven configuration:
- `EMBEDDING_PROVIDER`
- `EMBEDDING_MODEL`
- `EMBEDDING_DIMENSION`
- `EMBEDDING_BATCH_SIZE`
- `EMBEDDING_TIMEOUT`

Provider implementation should be isolated behind a small local interface so the first provider does not leak throughout ingestion code.

## Status Model

Track embedding state separately from parsing:
- `pending`
- `processing`
- `completed`
- `failed`

At minimum, status can live on `Chunk` rows. A later change may add document-level aggregate status or a dedicated embedding job model if operational needs grow.

## Verification

- Unit tests for provider interface using a deterministic fake embedding provider.
- Backend tests that parse text, run embedding generation, and assert vectors/status are saved.
- Migration check against Docker PostgreSQL.
- A small smoke path confirming pgvector extension and vector column are available.
