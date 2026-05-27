## Context

The ingestion pipeline now produces searchable chunk embeddings, and `POST /api/retrieval/search/` returns source-rich retrieval hits. Chat/Q&A should build on that retrieval layer, not duplicate vector search. The user selected DashScope Qwen for answer generation.

## Goals / Non-Goals

**Goals:**
- Add a backend ask endpoint for grounded Q&A.
- Use retrieved chunks as prompt context.
- Return citations derived from retrieval hits.
- Persist conversations and user/assistant messages.
- Keep provider calls isolated behind a small adapter with fake test support.

**Non-Goals:**
- Streaming responses.
- Multi-turn context compression.
- Frontend chat UI.
- Reranking or tool calling.
- Fine-grained permissions beyond existing authenticated API access.

## Decisions

### Endpoint Shape

Use `POST /api/chat/ask/`.

Rationale: Chat is an action rather than CRUD on one model, and a dedicated `/api/chat/` prefix matches the existing `/api/retrieval/` style.

### Provider

Use DashScope Qwen through the OpenAI-compatible chat completions endpoint by default:
- `CHAT_PROVIDER=dashscope`
- `CHAT_DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1`
- `CHAT_MODEL=qwen-plus`

Rationale: This reuses the provider pattern from embeddings and works well from China. A fake provider remains available for tests.

### Persistence

Add `Conversation` and `Message` models:
- Conversation belongs to a knowledge base and stores title/model metadata.
- Message belongs to a conversation and stores role, content, citations, model, and token metadata where available.

Rationale: The first UI can immediately show history, and future chat improvements can use prior messages.

### Prompting and Citations

The service retrieves top chunks, formats numbered source snippets, asks Qwen to answer from the provided context, and returns citations from the retrieval results. Citations are deterministic metadata from retrieval, not parsed from model text.

Rationale: Returning deterministic citations avoids depending on model formatting and gives the frontend reliable source cards.

## Risks / Trade-offs

- **Risk: Qwen answers beyond context** -> System prompt instructs the model to answer only from sources and say when context is insufficient.
- **Risk: Provider outage** -> Return a dvadmin error envelope without losing the user question.
- **Risk: Very long chunks exceed model context** -> Limit retrieved chunks and trim prompt snippets conservatively.
- **Risk: Citation score is retrieval score, not answer confidence** -> Document score semantics clearly.

## Migration Plan

Add new conversation/message tables. No existing data migration is required.

Rollback is removing the new route/service/models after rolling back the migration. Existing document, chunk, embedding, and retrieval data remain unaffected.
