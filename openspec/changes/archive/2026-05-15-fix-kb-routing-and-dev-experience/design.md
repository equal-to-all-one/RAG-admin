## Context

The Knowledge Base application's routing config was mistakenly double-mapping `api/knowledge` up into `api/`, causing requests to have a convoluted URL structure. Concurrently, developers setting up the project locally are missing clear directions on setting up Vite's HMR along side the Docker resources, impacting the developer experience.

## Goals / Non-Goals

**Goals:**
- Clean up backend Django routing for the `application.knowledge_base.urls` to map to `api/` natively, dropping the redundant `api/knowledge/` in favor of paths matching `api/knowledge_base/` inside the target module.
- Provide clear instructions on orchestrating standard Docker containers (Postgres, Redis, Django backend) with the local NPM server proxy proxying to Django properly for Vite usage.

**Non-Goals:**
- Complete restructuring of the frontend or backend architecture.
- Moving the Docker orchestration completely out of `docker-compose.yml`.

## Decisions

- **URL Prefix Removal**: By modifying `path("api/knowledge/", include("application.knowledge_base.urls"))` to `path("api/", include("..."))` in `backend/application/urls.py`, we flatten the path. 

## Risks / Trade-offs

- **Risk**: Any existing frontend or third-party client that currently leverages `api/knowledge/...` will break.
  **Mitigation**: Given the relative recentness of this API structure and its ongoing active development, a synchronized update of API URL references (if any exist in the client codebase directly) alongside this routing switch is manageable. 
