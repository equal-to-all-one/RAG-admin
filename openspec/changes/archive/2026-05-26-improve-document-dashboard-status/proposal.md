## Why

The document dashboard can upload and inspect jobs, but users must manually refresh to follow asynchronous parsing. The dashboard should surface in-progress ingestion and failures without making users guess whether a background task is still running.

## What Changes

- Add automatic status polling while visible documents have `pending` or `processing` ingest jobs.
- Refresh the status drawer while it is open for an active document.
- Stop polling when all visible jobs are terminal or when the dashboard unmounts.
- Keep failure messages visible in the document table and drawer.

## Capabilities

### New Capabilities

### Modified Capabilities
- `document-dashboard-ui`: Document status display should automatically refresh active ingest jobs and expose failures clearly.

## Impact

- **Frontend**: `web/src/views/knowledge_base/dashboard/index.vue`
- **Backend**: No endpoint changes.
- **User workflow**: Upload users can see pending/processing/completed/failed transitions without manual refresh.
