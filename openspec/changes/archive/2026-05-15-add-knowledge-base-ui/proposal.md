## Why

The AI Knowledge Base needs a user interface that aligns with the mental model of a dedicated workspace rather than a simple database table. A portal-based approach with cards for each Knowledge Base, leading to a dedicated dashboard, provides a more intuitive and scalable user experience for future features like document management and Q&A pairs.

## What Changes

- A new `knowledge-base` module will be added to the frontend views.
- **Portal View**: A card-based list view (`/knowledge_base/portal/index.vue`) displaying all accessible Knowledge Bases using native Element Plus components (`<el-row>`, `<el-col>`, `<el-card>`).
- **Create/Edit Form**: A modal dialogue within the portal for creating and editing Knowledge Base metadata (`name`, `description`, `visibility`, `status`) using `<el-form>`.
- **Frontend Enums**: Local mapping of `visibility` (0=Private, 1=Public) and `status` (0=Disabled, 1=Active) to Element Plus tag colors.
- **Dashboard View**: A dedicated workspace view (`/knowledge_base/dashboard/index.vue`) accessible by clicking "Manage" on a portal card. It will use `<el-tabs>` to separate configurations (e.g., "Documents", "Settings").

## Capabilities

### New Capabilities

- `knowledge-base-ui`: The frontend interface for managing Knowledge Bases, including the portal and dashboard views.

### Modified Capabilities

- `knowledge-base`: Existing spec provides the backend APIs, but UI capabilities will now consume them. (No strict requirement changes to backend, purely additive UI).

## Impact

- **Frontend**: Adds new views under `web/src/views/knowledge_base/`.
- **Routing**: Requires dynamic menu configuration in the backend to point to the new Vue components.
- **Dependencies**: Relies on existing `element-plus` components. Does not use `fast-crud` for the initial portal layout to maintain design flexibility.
