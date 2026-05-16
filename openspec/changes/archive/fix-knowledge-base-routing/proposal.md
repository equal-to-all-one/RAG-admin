## Change: Fix Knowledge Base Frontend Routing (2026-05-16)

### Summary

The Knowledge Base frontend views (`web/src/views/knowledge_base/...`) were added, but the pages do not appear at runtime because the application is configured to use backend-controlled routes (`isRequestRoutes: true`). The backend menu/router payload does not contain menu entries that map to the new `knowledge_base` views (or uses component strings that do not match the frontend's import conventions). This change ensures the backend menu provides the correct route entries and component names so the portal and dashboard pages render.

### Why

- Symptoms: clicking the Knowledge Base UI or visiting `/knowledge_base/portal` results in no page or a 404, and backend logs show 404 requests for `/api/knowledge_base/`.
- Root cause: The front-end uses backend-driven routing (see `web/src/stores/themeConfig.ts` `isRequestRoutes: true`) and expects route definitions from `/api/system/menu/web_router/`. The backend menu entries for the KB UI are missing or have mismatched `web_path` / `component_name` fields.

### What to change

1. Add or update backend menu entries that expose the Knowledge Base portal and dashboard to the web router API. Each entry should include `web_path` and `component_name` values that match the Vite glob loader conventions used by the frontend.
2. Ensure the backend `menu` API (`/api/system/menu/web_router/`) returns the new entries under the role(s) that should see them (e.g., `admin`).
3. Optional: add a developer note in the frontend docs explaining the `component_name` string format (examples below).

### Proposed backend menu record examples

Example menu items to return from `/api/system/menu/web_router/` (JSON simplified):

```json
{
  "name": "Knowledge Base",
  "web_path": "/knowledge_base/portal",
  "component_name": "knowledge_base/portal/index",
  "title": "Knowledge Base",
  "visible": true,
  "cache": false,
  "is_iframe": false,
  "is_catalog": false,
  "icon": "iconfont icon-knowledge"
}

{
  "name": "KB Dashboard",
  "web_path": "/knowledge_base/dashboard",
  "component_name": "knowledge_base/dashboard/index",
  "title": "KB Dashboard",
  "visible": true
}
```

Notes:
- The frontend loader expects `component_name` values that, when matched against `import.meta.glob('../views/**/*.{vue,tsx}')`, uniquely identify the target file. Using `knowledge_base/portal/index` and `knowledge_base/dashboard/index` follows the directory structure currently in `web/src/views/knowledge_base/`.

### Impact

- Frontend: the routes will appear in the left menu and navigate correctly to the portal and dashboard components.
- Backend: add menu data (DB inserts/fixtures) and ensure the menu API includes the entries.
- No schema migrations required for models; only menu data/fixtures are affected.

### Rollout / Testing

1. Add the menu entries in a development fixture or via the admin UI.
2. Start backend and frontend (Vite) in dev mode. Visit the app and confirm the Knowledge Base portal appears in the menu and `/knowledge_base/portal` renders.
3. Click "Manage" and confirm `/knowledge_base/dashboard?id=<id>` loads the dashboard view.
4. Verify the `/api/system/menu/web_router/` payload contains the entries.

### Acceptance Criteria

- Visiting `/knowledge_base/portal` shows the portal page (cards listing KBs).
- Clicking Manage opens the dashboard for the selected KB.
- The frontend menu displays Knowledge Base entries for authorized roles.
- No modification of `isRequestRoutes` is required.
