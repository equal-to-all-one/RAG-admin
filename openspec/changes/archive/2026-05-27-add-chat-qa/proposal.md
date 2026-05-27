## Why

The system can retrieve relevant chunks from uploaded documents, but users still need an answer-generation layer that turns retrieval results into grounded responses with citations. DashScope Qwen is the chosen China-friendly LLM provider for this step.

## What Changes

- Add chat/Q&A API that accepts a question scoped to one knowledge base.
- Retrieve top chunks using the existing vector retrieval service.
- Call DashScope Qwen through an OpenAI-compatible chat adapter.
- Return an answer with citations pointing to the source chunks/documents.
- Persist conversations and messages so future UI can show chat history.
- Add provider configuration, tests, endpoint documentation, and Docker smoke verification.

## Capabilities

### New Capabilities
- `chat-qa`: Grounded question answering over retrieved knowledge-base chunks.
- `chat-history`: Conversation and message persistence for Q&A sessions.

### Modified Capabilities
- `vector-retrieval`: Retrieval results must be reusable as citations for chat answers.

## Impact

- **Backend models/migrations**: Conversation and message tables.
- **Backend APIs**: New `/api/chat/ask/` endpoint.
- **Backend services**: DashScope Qwen chat provider and answer orchestration.
- **Configuration**: Chat provider/model/API-key/base-url/timeout settings.
- **Tests/docs**: API tests with fake chat provider, endpoint contract updates, OpenSpec deltas.
