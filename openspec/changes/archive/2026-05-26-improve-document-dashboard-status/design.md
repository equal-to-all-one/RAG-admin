## Overview

Enhance the existing document dashboard with a small polling loop scoped to active ingest jobs. The dashboard already fetches `/api/documents/{id}/status/`; this change reuses that endpoint and starts polling only when the latest visible job is not terminal.

## Behavior

- After document list load or upload, fetch latest job statuses for visible rows.
- If any latest job is `pending` or `processing`, start a short interval poll.
- Each poll refreshes visible row statuses and, if the status drawer is open, refreshes that document's job timeline.
- Stop the interval when no active jobs remain, the selected knowledge base changes, or the component unmounts.
- Failed jobs keep their error text visible in the table and drawer.

## Constraints

- Keep the feature frontend-only and reuse existing document status APIs.
- Avoid polling when there are no active jobs.
- Avoid creating overlapping intervals.
