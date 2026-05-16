## ADDED Requirements

### Requirement: Knowledge Base Portal Layout
The frontend SHALL provide a portal view located at `web/src/views/knowledge_base/portal/index.vue` that displays all accessible knowledge bases in a card grid format.

#### Scenario: Portal Rendering
- **WHEN** the user navigates to the portal view
- **THEN** the system fetches data from `/api/knowledge_base/`
- **THEN** displays a grid of cards, where each card represents a Knowledge Base and shows its `name`, `description`, `visibility` tag, and `status` tag.

### Requirement: Knowledge Base Creation and Editing
The system SHALL allow users to create and edit Knowledge Bases directly from the Portal view using a modal dialog.

#### Scenario: Open Create/Edit Dialog
- **WHEN** the user clicks "Add New" or "Edit" on a card
- **THEN** an Element Plus dialog opens with a form containing inputs for `name`, `description`, `visibility`, and `status`.

#### Scenario: Submit Dialog
- **WHEN** the user submits the valid form
- **THEN** the UI payload is sent to the backend `/api/knowledge_base/` via POST or PUT
- **THEN** the portal view refreshes upon success.

### Requirement: Knowledge Base Enums Mapping
The frontend SHALL map backend integer values for visibility and status to visually distinct labels in the UI.

#### Scenario: Map Values
- **WHEN** rendering tags or list options
- **THEN** visibility `0` maps to "Private", `1` maps to "Public"
- **THEN** status `0` maps to "Disabled", `1` maps to "Active".

### Requirement: Knowledge Base Dashboard Entry
The portal view SHALL provide a way to navigate into a dedicated dashboard for a specific Knowledge Base.

#### Scenario: Navigate to Dashboard
- **WHEN** the user clicks a "Manage" button on a portal card
- **THEN** the application routes to the Dashboard view (`web/src/views/knowledge_base/dashboard/index.vue`) passing the specific Knowledge Base ID
- **THEN** the Dashboard view is displayed with an initial Tab layout (e.g., "Documents", "Settings").
