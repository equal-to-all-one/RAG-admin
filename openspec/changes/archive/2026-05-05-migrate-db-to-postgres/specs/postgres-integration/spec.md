## ADDED Requirements

### Requirement: Connect to PostgreSQL Runtime
The application MUST support connecting to a PostgreSQL 15+ database using the `psycopg2-binary` driver.

#### Scenario: App boots and connects
- **WHEN** the application starts with valid credentials targeting a Postgres instance
- **THEN** the Django application successfully connects to the database.

### Requirement: Provision PostgreSQL locally
The local Docker orchestration tools MUST provision a PostgreSQL database service running on the standard PostgreSQL port (5432).

#### Scenario: Docker compose up
- **WHEN** the developer runs `docker-compose up -d`
- **THEN** a `postgres` container starts up and is ready to accept connections.