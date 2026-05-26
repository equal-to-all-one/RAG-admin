## Why

Per-document status is useful, but administrators still lack one place to inspect all ingestion activity for a knowledge base. A monitoring view makes failures, stuck jobs, and recent processing history easier to find without opening each document row.

## What Changes

- Add a backend endpoint to list ingest jobs across a knowledge base with filters for document, status, and file name.
- Add a Jobs tab to the knowledge-base dashboard showing job status, document name, timing, and error messages.
- Add refresh and lightweight polling for active jobs in the monitoring tab.

## Capabilities

### New Capabilities
- `ingest-job-monitoring`: Knowledge-base-level monitoring of document ingestion jobs.

### Modified Capabilities
- `document-dashboard-ui`: Dashboard gains a job monitoring tab for failure visibility.

## Impact

- **Backend**: `knowledge_base` viewsets, serializers, routes, and tests.
- **Frontend**: Dashboard API wrapper and tab UI.
- **Docs/specs**: New capability covering monitoring endpoint and behavior.
