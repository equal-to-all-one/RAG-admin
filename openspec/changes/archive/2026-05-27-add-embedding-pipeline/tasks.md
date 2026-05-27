## 1. Storage and Migration

- [x] 1.1 Add pgvector dependency and confirm Django integration approach.
- [x] 1.2 Add migration to enable the PostgreSQL `vector` extension.
- [x] 1.3 Add pgvector-backed embedding storage to `Chunk`.
- [x] 1.4 Add embedding status/error/model/dimension metadata to chunks or an equivalent tracking model.
- [x] 1.5 Keep or migrate the existing JSONField explicitly so no data path is ambiguous.

## 2. Embedding Provider Configuration

- [x] 2.1 Add env/settings for provider, model, dimension, batch size, and timeout.
- [x] 2.2 Implement a provider interface with a deterministic fake provider for tests.
- [x] 2.3 Implement the first real provider adapter behind that interface.
- [x] 2.4 Validate vector dimensions before saving embeddings.

## 3. Embedding Task Pipeline

- [x] 3.1 Add an embedding task that processes chunks in batches.
- [x] 3.2 Trigger embedding after document parsing creates chunks.
- [x] 3.3 Record embedding failures without hiding successful parsing.
- [x] 3.4 Add retry-safe behavior for failed or missing chunk embeddings.

## 4. Tests and Verification

- [x] 4.1 Add tests for provider interface and dimension validation.
- [x] 4.2 Add tests for embedding task success and failure paths.
- [x] 4.3 Run Django checks/tests in Docker.
- [x] 4.4 Run migration dry-run/checks in Docker.
- [x] 4.5 Update endpoint/development docs if new env vars are required.
