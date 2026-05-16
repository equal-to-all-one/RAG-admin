## 1. Backend Routing Adjustments

- [x] 1.1 Update `backend/application/urls.py` replacing `path("api/knowledge/", include("application.knowledge_base.urls"))` with `path("api/", include("application.knowledge_base.urls"))`.

## 2. Documentation Updates

- [x] 2.1 Update developer documentation (`README.md` or similar) to document the "Option A" process for frontend local dev workflows, describing Vite local execution alongside a Dockerized backend.