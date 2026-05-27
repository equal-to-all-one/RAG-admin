## 1. Provider and Configuration

- [x] 1.1 Add chat provider settings for provider, DashScope base URL/API key, model, temperature, max tokens, and timeout.
- [x] 1.2 Implement a chat provider interface with deterministic fake provider support.
- [x] 1.3 Implement DashScope Qwen through the OpenAI-compatible chat completions API.
- [x] 1.4 Convert provider errors into local chat exceptions.

## 2. Persistence

- [x] 2.1 Add Conversation and Message models.
- [x] 2.2 Add migrations for chat history tables.
- [x] 2.3 Add serializers for conversation/message output where needed.

## 3. Chat Orchestration and API

- [x] 3.1 Implement an ask service that retrieves chunks, builds grounded prompt context, and calls the chat provider.
- [x] 3.2 Persist user and assistant messages for successful answers.
- [x] 3.3 Persist failed assistant message state when provider generation fails after the user message is stored.
- [x] 3.4 Add request validation for `knowledge_base_id`, `question`, optional `conversation_id`, and bounded `top_k`.
- [x] 3.5 Add `POST /api/chat/ask/` under the canonical API route tree.
- [x] 3.6 Return answer, conversation ID, message IDs, provider/model, and citations.

## 4. Tests

- [x] 4.1 Add tests for successful ask with fake chat provider and citations.
- [x] 4.2 Add tests for conversation continuation.
- [x] 4.3 Add tests for empty retrieval context.
- [x] 4.4 Add tests for request validation.
- [x] 4.5 Add tests for provider failure persistence.

## 5. Documentation and Verification

- [x] 5.1 Update endpoint docs with chat env vars and `/api/chat/ask/` contract.
- [x] 5.2 Run Django checks/tests in Docker.
- [x] 5.3 Run migration dry-run/checks in Docker.
- [x] 5.4 Run a live Docker smoke test with DashScope Qwen if provider configuration is available.
