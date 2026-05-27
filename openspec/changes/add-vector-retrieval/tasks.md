## 1. Retrieval Service

- [ ] 1.1 Add a retrieval helper that embeds a query using the existing embedding provider.
- [ ] 1.2 Validate query vector dimensions against the configured embedding and storage dimensions.
- [ ] 1.3 Implement pgvector cosine-distance search over completed chunk embeddings.
- [ ] 1.4 Filter retrieval candidates by `knowledge_base_id` and exclude chunks without completed vectors.
- [ ] 1.5 Return source metadata, distance, and relevance score for each result.

## 2. API Contract

- [ ] 2.1 Add request/response serializers or equivalent validation for retrieval search.
- [ ] 2.2 Add `POST /api/retrieval/search/` under the canonical API route tree.
- [ ] 2.3 Enforce required `knowledge_base_id`, non-empty `query`, and bounded `top_k`.
- [ ] 2.4 Convert provider/search failures into dvadmin error envelopes without mutating chunk records.

## 3. Tests

- [ ] 3.1 Add tests for successful retrieval ordering with deterministic fake embeddings.
- [ ] 3.2 Add tests for knowledge-base filtering and excluding unavailable embeddings.
- [ ] 3.3 Add tests for request validation failures.
- [ ] 3.4 Add tests for query embedding/provider failure handling.

## 4. Documentation and Verification

- [ ] 4.1 Update `docs/api-endpoint-contract.md` with the retrieval endpoint contract.
- [ ] 4.2 Run Django checks/tests in Docker.
- [ ] 4.3 Run migration dry-run/checks in Docker.
- [ ] 4.4 Run a live Docker smoke test against embedded chunks if provider configuration is available.
