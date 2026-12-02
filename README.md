# Logistics Tracker

## GitHub Codespaces

Open the repository in a Codespace. The dev container starts the application
container, a PostgreSQL 16 service, and a Redis 7 service. The API container can
connect to PostgreSQL using `postgres` and Redis using `redis` as their hostnames
(both on their default ports). Redis is also forwarded to port 6379 in the
Codespace. Python dependencies, including the Redis client, are installed after
the container is created.
The dev container uses the Codespaces host Docker daemon through the
Docker-outside-of-Docker feature. After changing this setting, rebuild the
container with **Codespaces: Rebuild Container**. Verify access with
`docker version` and `docker compose version`.

Start the API from the workspace:

```bash
uvicorn src.main:app --reload --host 0.0.0.0
```

The API is available on port 8000, PostgreSQL on port 5432, and Redis on port
6379.
The development database credentials are `postgres` / `postgres`; do not use
these credentials outside local development.

## Tests

Tests use the separate `TEST_DATABASE_URL` from `.env`. Its database name must
contain `test` and must differ from `DATABASE_URL`. In the dev container, create
the example database once with:

```bash
docker compose -f .devcontainer/docker-compose.yml exec postgres createdb -U postgres logistics_test_db
```

Then run the tests with:

```bash
python -m pytest
```

## Production deployment

The `.devcontainer` setup is for development only. For a single-host production
deployment, use the separate production image and Compose file:

```bash
cp .env.production.example .env.production
```

Replace the example credentials with unique random values. For example, use
`openssl rand -hex 32` to generate hex-only passwords and a JWT secret; use the
same value for `APP_DB_PASSWORD` and the password in `DATABASE_URL`.
`.env.production` is git-ignored; do not commit it or use the development
credentials from `.env`.

The production startup runs Alembic migrations before starting the API. Review
and test migrations against a staging database before deploying schema changes.

Deploy with:

```bash
docker compose --env-file .env.production -f compose.production.yaml up -d --build
```

The API is bound to `127.0.0.1:8000`. Put a TLS-terminating reverse proxy or
load balancer in front of it; PostgreSQL and Redis have no published host ports.
The deployment uses a single Uvicorn worker because WebSocket connections are
currently held in process memory. Take regular PostgreSQL backups and test
restores before relying on the deployment. The named database and Redis volumes
provide persistence, but are not backups.
