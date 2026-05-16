## Why

The current API routing for the Knowledge Base introduces an unwanted double prefix, which complicates the API structure. Additionally, developers lack clear documentation on utilizing Vite's hot-reloading side-by-side with Dockerized backend services, slowing down local frontend development iteration.

## What Changes

- Update `backend/application/urls.py` to change `path("api/knowledge/", include("application.knowledge_base.urls"))` to `path("api/", include("application.knowledge_base.urls"))` to fix the double URL prefix.
- Document a new "Option A" development workflow in `README.md` (or relevant developer guide) enabling local frontend Vite hot-reloading (`npm run dev`) while running the backend services (`dvadmin3-django`, Postgres, Redis) in Docker.

## Capabilities

### New Capabilities
- `frontend-dev-workflow`: Establish explicit guidelines & workflow for Vite hot-reloading during local frontend development combined with a Dockerized backend.

### Modified Capabilities
- `knowledge-base`: Updating structural API routing paths to flatten the API namespace.

## Impact

- `backend/application/urls.py` structure will change, potentially impacting any clients expecting the `api/knowledge/` prefix.
- Developer documentation (`README.md`) will be enriched with local workflow instructions.