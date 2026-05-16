## Context

The system currently has a backend `KnowledgeBase` model with DRF APIs (from `add-knowledge-base-model`), but no frontend interface. The UX goal is to treat Knowledge Bases as dedicated workspaces ("Portals" and "Dashboards") rather than standard data tables, differing from the typical `fast-crud` heavy approach used elsewhere in the Django-Vue3-Admin frontend.

## Goals / Non-Goals

**Goals:**
- Provide a card-based "Portal" for users to view and manage their Knowledge Bases.
- Provide a "Dashboard" view (accessed via the Portal) to serve as a focused workspace for a specific Knowledge Base.
- Map backend integer enums (`visibility`, `status`) to user-friendly frontend UI tags.
- Consume the existing `/api/knowledge_base/` endpoints.

**Non-Goals:**
- Do not build Document upload/management or Q&A pair interfaces in this change (reserved for future specs).
- Do not build backend system dictionaries for the enums yet; use hardcoded frontend mappings for MVP.
- Do not override the dynamic backend routing system; views will be mapped manually via the admin menu interface post-deployment.

## Decisions

**1. Vue Component Structure**
- *Decision*: Create two primary views: `web/src/views/knowledge_base/portal/index.vue` and `web/src/views/knowledge_base/dashboard/index.vue`.
- *Rationale*: Clearly separates the birds-eye list view (Portal) from the zoomed-in workspace view (Dashboard), laying the foundation for complex nested features (documents, settings) inside the Dashboard.

**2. Layout Strategy**
- *Decision*: Use native Element Plus components (`<el-row>`, `<el-col>`, `<el-card>`) for the Portal instead of `fast-crud`.
- *Rationale*: A card grid layout provides a better mental model for a "workspace" than a data grid. `fast-crud` is powerful but can be rigid when forcing grid/card visual layouts instead of rows. 

**3. Status & Visibility Mapping**
- *Decision*: Hardcode mappings in the frontend (e.g., `0: { label: 'Private', color: 'info' }`).
- *Rationale*: Faster MVP implementation without needing to seed backend tables for system dictionaries immediately.

## Risks / Trade-offs

- *Risk*: Hardcoded enum dictionaries in the frontend may drift from backend definitions over time.
  - *Mitigation*: Ensure the backend spec clearly documents its integer constraints. Move to dynamic dictionaries in the future if these statuses become configurable.
- *Risk*: Not using `fast-crud` means losing out-of-the-box features like built-in pagination, search form handling, and form validation bindings.
  - *Mitigation*: We will implement a simple manual API fetch with standard Element Plus `<el-form>` validation for the Create/Edit modal to keep the complexity low for this specific UI.
