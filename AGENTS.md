# Django-Vue3-Admin Workspace Instructions

This is the central instruction file for AI coding agents working on the Django-Vue3-Admin project.

## About the Project
Django-Vue3-Admin is a comprehensive basic development platform based on the RBAC (Role-Based Access Control) model.
It follows a frontend-backend separation architecture:
- **Backend:** Python + Django 3.2.x + Django REST Framework + SimpleJWT
- **Frontend:** Vue 3 + TypeScript + Pinia + fastcrud + Element Plus + Vite

## Project Structure
- `backend/`: Django project root containing Python source code, Django apps (`application/`, `dvadmin/`), plugins, and more.
- `web/`: Frontend Vue 3 project utilizing Vite and TypeScript.
- `docker_env/`: Docker context configurations for deployment and testing (nginx, mysql, redis, celery, etc).

## Important Commands

### Frontend (`cd web`)
- **Install dependencies:** `npm install`
- **Development Server:** `npm run dev`
- **Build for Production:** `npm run build`
- **Lint:** `npm run lint-fix`

### Backend (`cd backend`)
- **Install Dependencies:** `pip install -r requirements.txt`
- **Database Migrations:** `python manage.py makemigrations` and `python manage.py migrate`
- **Run Server Run:** `python manage.py runserver`

### Docker Compose
- Run `docker-compose up -d` to spin up the entire application stack including caching and backend dependencies (`dvadmin3-web`, `dvadmin3-django` etc).

## Code Conventions
- Use `fast-crud` and `element-plus` for UI layout and tables in the frontend.
- Utilize class-based views or viewsets in `dvadmin/` for backend logic (DRF).
- The REST API heavily relies on token models via `SimpleJWT` for authentication. Do not roll out custom standard token handlers unless testing or specialized.
- When generating files, follow the standard multi-tenant or RBAC modular patterns established in `backend/dvadmin/system/`.

## Working with Dependencies
- For backend, make sure to read `/backend/requirements.txt` before adding pip packages.
- For frontend, all UI component dependency updates should be checked against `package.json` `@fast-crud` and `element-plus`.
