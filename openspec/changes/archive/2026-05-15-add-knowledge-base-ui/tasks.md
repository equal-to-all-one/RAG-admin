## 1. Setup and Frontend Enums

- [x] 1.1 Create the folder structure: `web/src/views/knowledge_base/portal/` and `web/src/views/knowledge_base/dashboard/`.
- [x] 1.2 Create `web/src/views/knowledge_base/portal/api.ts` to house the REST API request functions for the Knowledge Base model (using standard project axios/fetch wrappers).
- [x] 1.3 Create the frontend enum dictionary variables for visibility (Private/Public) and status (Disabled/Active) in a shared constants file or within `api.ts`.

## 2. Portal View Implementation

- [x] 2.1 Create the `web/src/views/knowledge_base/portal/index.vue` page framework, including fetching the data list on mount.
- [x] 2.2 Build the Card Grid layout (`<el-row>`, `<el-col>`, `<el-card>`) mapping over the fetched Knowledge Bases.
- [x] 2.3 Implement the visual tags using Element Plus components mapping the dictionary enums (e.g. `<el-tag type="success">`).

## 3. Create/Edit Dialog Implementation

- [x] 3.1 Build the standard `<el-dialog>` and `<el-form>` inside `portal/index.vue` for creating/editing a Knowledge Base.
- [x] 3.2 Wire the form submit logic to the `POST` / `PUT` API functions.
- [x] 3.3 Ensure the list re-fetches upon a successful create/delete/edit action in the portal.

## 4. Dashboard Workspace Implementation

- [x] 4.1 Create the basic layout for `web/src/views/knowledge_base/dashboard/index.vue`.
- [x] 4.2 Wire the "Manage" button in the Portal's cards to navigate to the Dashboard (passing the base's ID in params or query).
- [x] 4.3 Add the base `<el-tabs>` outline for the Dashboard (e.g., Placeholder Tabs for "Documents" and "Settings").
