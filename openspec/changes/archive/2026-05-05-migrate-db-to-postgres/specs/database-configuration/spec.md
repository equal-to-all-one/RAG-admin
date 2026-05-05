## ADDED Requirements

### Requirement: Django Database Backend Settings
The application settings SHALL configure `DATABASES['default']['ENGINE']` to be `django.db.backends.postgresql`.

#### Scenario: Validate database backend
- **WHEN** developers run standard Django DB commands
- **THEN** Django uses the Postgres database dialect and connects using `psycopg2-binary`.

### Requirement: Remove alternative databases
The settings and requirements SHALL NOT load MySQL or SQLite drivers if they conflict or are no longer functionally required by the codebase.

#### Scenario: Clean dependency tree
- **WHEN** building the backend container
- **THEN** PostgreSQL drivers are installed and no unnecessary database environments are spun up.