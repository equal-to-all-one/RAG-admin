## Context

The knowledge-base dashboard already contains document upload, status, versions, and job monitoring. It has a Q&A placeholder tab. The backend now exposes `POST /api/chat/ask/`, returning answer text, `conversation_id`, message IDs, model/provider, and citations.

## Goals / Non-Goals

**Goals:**
- Provide a usable Q&A tab inside the current dashboard.
- Keep conversation continuation in memory with the returned `conversation_id`.
- Show citations as inspectable source cards.
- Keep styling operational and consistent with the dashboard.

**Non-Goals:**
- Conversation history list/sidebar.
- Markdown rendering.
- Streaming answers.
- Source document preview/download.

## Decisions

### Location

Implement inside `web/src/views/knowledge_base/dashboard/index.vue` by replacing the Q&A placeholder.

Rationale: The dashboard already has the current `knowledge_base_id` from route query/params and does not require menu fixture changes.

### Interaction

Use a compact two-column chat layout:
- left/main: user and assistant messages
- right/inline: citations under assistant messages

Rationale: This keeps sources close to the answer and works for repeated operational use.

### Conversation Continuation

Store the last `conversation_id` in component state and include it on subsequent asks. Provide a reset button to start a new conversation.

Rationale: This delivers continuation without needing a conversation-list API.

## Risks / Trade-offs

- **Risk: Long citations crowd the panel** -> Collapse citation cards and clamp content height.
- **Risk: Chat requests exceed default frontend timeout** -> Use a longer request timeout for `/api/chat/ask/`.
- **Risk: No documents/embeddings yet** -> Show the backend's no-context answer and empty citation state.
