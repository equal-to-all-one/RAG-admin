# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Django-Vue3-Admin is an RBAC-based rapid development platform with frontend-backend separation. This fork extends it with RAG knowledge-base management. UI and documentation are in Chinese.

- **Backend:** Python Django 4.2 + Django REST Framework 3.15 + SimpleJWT
- **Frontend:** Vue 3.4 + Composition API + TypeScript + Vite 5 + Element Plus + fast-crud
- **Database:** PostgreSQL 15 (pgvector) via Docker, or SQLite3 for local dev
- **Cache/Queue:** Redis + Celery + django-celery-beat
- **WebSocket:** Django Channels 4.1 + channels-redis
- **rag reference**: 
    - https://github.com/aparsoft/django-nextjs-chatbot.git
    - https://github.com/equal-to-all-one/Mini-RAG.git

## Common Commands

### Backend (`cd backend`)

```bash
pip install -r requirements.txt          # Install dependencies
python manage.py migrate                  # Apply migrations
python manage.py init                     # Seed initial RBAC data (required first time)
python manage.py init_area                # Seed China region data
python manage.py runserver 0.0.0.0:8000  # Development server
```

### Frontend (`cd web`)

```bash
npm install        # Install dependencies
npm run dev        # Development server (hot-reload, proxies /api to backend)
npm run build      # Production build
npm run lint-fix   # ESLint --fix on src/
```

### Docker (from project root)

```bash
docker-compose up -d              # Start all services (postgres, redis, django, celery, nginx)
docker-compose up -d --build      # Rebuild and start
./init.sh                         # First-run setup: generate passwords, start docker, migrate, seed
```

When using Docker for backend services but local frontend dev:
```bash
docker-compose up -d dvadmin3-django dvadmin3-postgres dvadmin3-redis
cd web && npm run dev
```

### Code Generator

```bash
./crud-gen.sh <app_name> <view_name> <table_name>
```
Generates a complete CRUD page (frontend API layer, fast-crud config, Vue component) by introspecting the database table.

## Architecture

### Backend-direct routing (default)

The frontend fetches its menu/routes from `/api/system/menu/web_router/` at runtime. Menu items carry a `component_name` that is matched against `web/src/views/**/*.{vue,tsx}` via Vite's `import.meta.glob`. This means new pages only need a menu entry in the database and a component file — no route config changes. The flag `isRequestRoutes` in `web/src/stores/themeConfig.ts` controls this.

### Core model inheritance

All business models inherit from `dvadmin.utils.models.CoreModel`, which provides:
- `id` (BigAutoField), `creator` (FK to User), `modifier`, `dept_belong_id`, `update_datetime`, `create_datetime`
- Custom manager for soft-delete-aware queries

### CustomModelViewSet pattern

`dvadmin.utils.viewset.CustomModelViewSet` extends DRF's `ModelViewSet` with:
- Per-action serializer classes (`create_serializer_class`, `update_serializer_class`, `list_serializer_class`, `retrieve_serializer_class`)
- Unified JSON response format via `SuccessResponse` / `DetailResponse` / `ErrorResponse`
- Built-in column-level RBAC filtering
- Import/export mixins

### RBAC system

Column-level granularity:
- **Menu permissions:** User → Role → Menu
- **Button permissions:** User → Role → Menu buttons (add/edit/delete per page)
- **Column/field permissions:** User → Role → which fields are visible/queryable per page

### Configuration dispatch

`backend/application/dispatch.py` loads dictionary and system config from the database into memory at startup (`settings.DICTIONARY_CONFIG`, `settings.SYSTEM_CONFIG`). Redis caching is optional.

### Knowledge base (RAG extension)

Located in `backend/application/knowledge_base/`. Core models: `KnowledgeBase`, `Document`, `DocumentVersion`, `IngestJob`, `Chunk` — all inherit from `CoreModel`. Frontend views in `web/src/views/knowledge_base/`.

### Docker network

Five containers on `177.10.0.0/16` with static IPs: `dvadmin3-web` (Nginx :18080), `dvadmin3-django` (Uvicorn :18000), `dvadmin3-postgres` (pgvector :15432), `dvadmin3-redis` (:6379), `dvadmin3-celery` (background worker).

## Key Files

| File | Role |
|---|---|
| `backend/application/settings.py` | Main Django settings |
| `backend/application/dispatch.py` | Config loader (dicts + system config → memory) |
| `backend/conf/env.py` | Local environment overrides (DB host, Redis, DEBUG) |
| `backend/dvadmin/utils/models.py` | `CoreModel` base class |
| `backend/dvadmin/utils/viewset.py` | `CustomModelViewSet` base class |
| `backend/dvadmin/system/fixtures/` | Initial RBAC data + `Initialize` class |
| `web/vite.config.ts` | Vite config (path aliases, proxy, build) |
| `web/src/router/backEnd.ts` | Backend-driven route resolution |
| `web/src/stores/themeConfig.ts` | `isRequestRoutes` flag |
| `docker-compose.yml` | Service orchestration |
| `openspec/config.yaml` | OpenSpec spec-driven development config |

## Behavioral Guidelines

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```
