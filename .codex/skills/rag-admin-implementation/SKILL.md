---
name: rag-admin-implementation
description: Implement scoped features in this Django/Vue RAG-admin project. Use when Codex is asked to add or fix knowledge-base, document ingestion, embedding, retrieval, chat, task monitoring, API routing, frontend dashboard, Docker, Celery, PostgreSQL, or OpenSpec-backed work in this repository.
---

# RAG Admin Implementation

## Workflow

1. Orient with `docs/future-development-guide.md`, `CLAUDE.md`, and the relevant OpenSpec artifact.
2. Verify the actual code path before editing; this repo has docs, specs, and implementation at different maturity levels.
3. Keep changes scoped to one capability: route fix, document UI, task status, embeddings, retrieval, chat, or monitoring.
4. Prefer existing local patterns:
   - Backend models inherit `dvadmin.utils.models.CoreModel`.
   - APIs use `dvadmin.utils.viewset.CustomModelViewSet`.
   - Serializers use `dvadmin.utils.serializers.CustomModelSerializer`.
   - Frontend requests use `web/src/utils/service.ts`.
   - Backend-driven routes depend on menu fixture `component_name` matching `web/src/views/**`.
5. Update or propose OpenSpec artifacts when a feature changes requirements.
6. Verify with the narrowest useful check: Django checks/tests, frontend type/build/lint, or targeted API smoke test.

## Backend Patterns

Knowledge-base code belongs in `backend/application/knowledge_base/`.

Use these files first:
- `models.py` for data shape
- `serializers.py` for API serialization
- `views.py` for viewsets and actions
- `tasks.py` for Celery ingestion work
- `parsers.py` for extraction and chunking
- `urls.py` for router exposure

Important rule: confirm route shape before wiring frontend. Nested include plus router registration can create duplicated segments.

## Frontend Patterns

Knowledge-base UI belongs in `web/src/views/knowledge_base/`.

Use Element Plus and existing admin conventions. Prefer feature-complete operational UI over decorative layouts:
- tables for documents and jobs
- upload controls with progress/state
- tags for statuses
- dialogs for create/edit details
- tabs only when they represent distinct workflows

Avoid implementing standalone frontend routes unless backend-driven menu routing cannot support the feature.

## RAG Roadmap Order

Prefer this sequence unless the user asks otherwise:

1. Fix API route alignment and document the final endpoint contract.
2. Complete document dashboard: upload, list, delete, status, versions.
3. Add ingestion job monitoring and failure visibility.
4. Add embeddings and decide JSONField vs pgvector migration.
5. Add vector retrieval endpoint.
6. Add conversation/message models and chat API.
7. Add Q&A frontend with cited sources.
8. Add tests around ingestion, retrieval, and chat behavior.

## Verification Hints

Backend:
- `cd backend`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- targeted Django tests when present

Frontend:
- `cd web`
- `npm run build`
- `npm run lint-fix` only when asked or when fixing lint

Docker/dev:
- `docker-compose up -d dvadmin3-django dvadmin3-postgres dvadmin3-redis`
- `cd web && npm run dev`

If a command fails because dependencies or services are missing, report the blocker and identify the exact service or package.
