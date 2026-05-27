## Why

The backend can answer questions with DashScope Qwen and return citations, but users do not yet have a frontend workflow to ask questions or inspect source chunks. A dashboard-integrated Q&A UI completes the first usable RAG loop.

## What Changes

- Replace the dashboard Q&A placeholder with a functional chat panel.
- Add a frontend API wrapper for `POST /api/chat/ask/`.
- Let users ask questions for the current knowledge base and continue the same conversation.
- Display assistant answers, loading/error states, and cited source cards.
- Preserve the current document/job dashboard structure.

## Capabilities

### New Capabilities
- `chat-qa-ui`: Frontend Q&A experience with cited sources in the knowledge-base dashboard.

### Modified Capabilities
- `document-dashboard-ui`: The dashboard Q&A tab becomes a functional chat interface instead of a placeholder.

## Impact

- **Frontend views**: `web/src/views/knowledge_base/dashboard/index.vue`
- **Frontend API**: `web/src/views/knowledge_base/dashboard/api.ts`
- **Verification**: frontend build/type check via `npm run build`
