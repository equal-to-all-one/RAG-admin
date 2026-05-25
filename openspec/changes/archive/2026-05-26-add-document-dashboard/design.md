## Context

The knowledge-base dashboard currently accepts a knowledge-base ID from route query or params, but the Documents tab is a placeholder. The backend route alignment change made the final document API contract:

- `GET /api/documents/`
- `POST /api/documents/upload/`
- `DELETE /api/documents/{id}/`
- `GET /api/documents/{id}/status/`
- `GET /api/documents/{id}/versions/`

## Decisions

1. **Local API module**
   Add `web/src/views/knowledge_base/dashboard/api.ts` so document-dashboard calls are colocated with the dashboard view.

2. **Table-first UI**
   Use an Element Plus table with filters, upload, actions, drawers, and pagination. This matches the admin nature of the project and avoids introducing a new page or route.

3. **Knowledge-base scoping**
   Pass `knowledge_base` when listing documents and `knowledge_base_id` when uploading. If no knowledge-base ID exists, disable upload and show a warning.

4. **Status and versions**
   Use drawers for status and version inspection so administrators can stay in the document list while reviewing details.

5. **Backend remains unchanged**
   The feature uses existing endpoints and does not modify models, serializers, or viewsets.

## Risks

- The backend currently returns DRF/dvadmin response envelopes; the frontend normalizes expected list and array responses.
- Full runtime validation depends on Docker backend availability.
