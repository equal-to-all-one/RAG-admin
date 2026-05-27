## Context

The backend can upload documents, parse them into chunks, and generate DashScope-compatible embeddings stored in pgvector. The next RAG capability needs to turn a user query into an embedding and use PostgreSQL vector distance ordering to find relevant chunks.

The existing route tree mounts knowledge-base features directly under canonical `/api/` prefixes (`/api/documents/`, `/api/ingest_jobs/`). Retrieval should follow that style instead of nesting under `/api/knowledge_base/`.

## Goals / Non-Goals

**Goals:**
- Add a focused backend retrieval endpoint for vector similarity search.
- Reuse the configured embedding provider to embed query text.
- Filter results by `knowledge_base_id`.
- Return source metadata needed by future citation UI and chat APIs.
- Keep retrieval read-only and easy to test with deterministic fake embeddings.

**Non-Goals:**
- Build a chat/conversation API.
- Add frontend Q&A UI.
- Add reranking, hybrid keyword search, or streaming responses.
- Add a pgvector ANN index immediately; exact ordering is acceptable for the current corpus size.

## Decisions

### Endpoint Shape

Use `POST /api/retrieval/search/`.

Rationale:
- Retrieval is an action over query text, not CRUD on one model.
- A dedicated `/api/retrieval/` prefix keeps the contract clear and avoids overloading document CRUD.
- POST avoids query-string length issues and keeps future options open for filters.

Alternative considered: `POST /api/knowledge_base/{id}/search/`. This is concise, but it does not match the current route style and complicates future cross-knowledge-base retrieval.

### Search Inputs

Request body:
- `knowledge_base_id` required integer.
- `query` required non-empty string.
- `top_k` optional integer, default 5, bounded to a conservative maximum such as 20.

Rationale:
- The first retrieval use case is scoped corpus search.
- A bounded `top_k` prevents accidental large result sets.

### Distance Metric

Use pgvector cosine distance ordering (`embedding_vector <=> query_vector`) and expose a normalized relevance score derived from that distance.

Rationale:
- Embedding retrieval usually expects angular/cosine similarity.
- pgvector supports cosine distance directly.
- Returning both stable ordering and a score prepares the citation and chat layers.

Alternative considered: inner product. This may be useful later if the provider guarantees normalized vectors, but cosine distance is safer as the initial contract.

### Query Embedding

Reuse `get_embedding_provider()` and existing dimension validation before querying.

Rationale:
- Query and chunk embeddings must come from the same configured provider/model/dimension.
- The existing fake provider keeps backend tests offline.

### Retrieval Filtering

Only chunks with `embedding_status='completed'` and non-null `embedding_vector` are eligible. Results are filtered through `document__knowledge_base_id`.

Rationale:
- Failed or pending embeddings should never appear as search hits.
- Knowledge-base scoping is required before chat can trust citations.

## Risks / Trade-offs

- **Risk: Exact vector search slows down on large corpora** -> Defer ANN index until enough data exists; document that an HNSW/IVFFlat index is the likely next performance step.
- **Risk: Query provider outage blocks retrieval** -> Surface a clear API error while leaving stored embeddings intact.
- **Risk: Provider/model mismatch produces poor ranking** -> Validate dimensions and record the configured model in docs; future work can add document-level embedding model filters.
- **Risk: Score interpretation can be misleading** -> Define score as a relevance value derived from cosine distance, not a calibrated probability.

## Migration Plan

No schema migration is required for the first retrieval endpoint. Deploy after the embedding pipeline migration is applied and chunks have completed embeddings.

Rollback is removing the route/view/service code; stored chunk embeddings remain valid.

## Open Questions

- Should retrieval include soft-deleted documents/chunks if the base viewset uses logical deletion semantics? Initial implementation should follow the project’s default queryset behavior.
- Should the first response include the full chunk content or a shortened preview? Initial contract should return full chunk content for chat assembly.
