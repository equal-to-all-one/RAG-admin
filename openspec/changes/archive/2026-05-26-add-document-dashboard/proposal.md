## Why

Knowledge-base administrators need to manage uploaded files from inside a knowledge-base workspace. The backend already exposes document list, upload, delete, status, and versions endpoints, but the frontend dashboard still shows a placeholder. Without a usable dashboard, document ingestion cannot be exercised from the product UI.

## What Changes

- Replace the placeholder Documents tab in `web/src/views/knowledge_base/dashboard/` with an operational document management surface.
- Add a dashboard-local API client for the canonical `/api/documents/` endpoints.
- Support document list, search/filter, pagination, upload, delete, status inspection, and version inspection.
- Keep Q&A and Settings tabs as placeholders for later changes.

## Capabilities

### New Capabilities

- `document-dashboard-ui`: A frontend dashboard for managing documents within a selected knowledge base.

## Impact

- Frontend only; no backend schema changes.
- Depends on the route contract from `/api/documents/`.
- Upload requires a knowledge-base ID from the dashboard route query or params.
