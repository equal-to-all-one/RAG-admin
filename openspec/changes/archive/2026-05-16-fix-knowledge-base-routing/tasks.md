## Tasks for 2026-05-16 Fix Knowledge Base Frontend Routing

- [x] 1. Add menu fixture entries for Knowledge Base portal and dashboard
   - Create or update fixture JSON (e.g., `dvadmin/system/fixtures`) to include the two menu records described in proposal.md.
   - Ensure `web_path` and `component_name` fields match `knowledge_base/portal/index` and `knowledge_base/dashboard/index`.

- [x] 2. Verify backend menu API
   - Start backend, call `/api/system/menu/web_router/` and confirm the entries appear in the response.

- [x] 3. Frontend verification
   - Run `npm run dev` in `web/` and confirm the left menu shows Knowledge Base entries.
   - Visit `/knowledge_base/portal` and validate the portal view loads data.

- [x] 4. Add developer docs (optional)
   - Add a short note in frontend README explaining how `component_name` strings map to `web/src/views/...` files and the expected format.

- [x] 5. QA / Acceptance
   - Confirm acceptance criteria from proposal.md are met.
