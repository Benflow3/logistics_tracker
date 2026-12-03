# Logistics Tracker

A logistics tracking API that demonstrates role-based workflows for customers,
drivers, and dispatchers. This is an early version of the project.

## Features

- User authentication
- Customer order creation
- Driver order lifecycle
- Driver location updates
- WebSocket broadcasts

## Tech Stack

- Python 3.12
- FastAPI and SQLAlchemy
- PostgreSQL and Redis
- Alembic, Docker, and GitHub Codespaces

## Prerequisites

- Python 3.12
- Docker Engine with the Docker Compose plugin

## Local development

The local development setup runs PostgreSQL and Redis in Docker, and runs the
API with Python on your machine.

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. In `.env`, change the database and Redis hostnames from `postgres` and
   `redis` to `localhost`. For example:

   ```dotenv
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/logistics_db
   TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/logistics_test_db
   REDIS_URL=redis://localhost:6379/0
   ```

3. Start the database and Redis:

   ```bash
   docker compose -f .devcontainer/docker-compose.yml up -d postgres redis
   ```

4. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   ```

   On Windows PowerShell, activate it with:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

5. Apply database migrations and start the API:

   ```bash
   alembic upgrade head
   python -m uvicorn src.main:app --reload
   ```

The API is available at `http://localhost:8000`. Stop it with Ctrl+C. To stop
the supporting services, run:

```bash
docker compose -f .devcontainer/docker-compose.yml down
```

A logistics tracking API that demonstrates role-based workflows for customers,
drivers, and dispatchers. This is an early version of the project.

## Features

- User authentication
- Customer order creation
- Driver order lifecycle
- Driver location updates
- WebSocket broadcasts

## Tech Stack

- Python 3.12
- FastAPI and SQLAlchemy
- PostgreSQL and Redis
- Alembic, Docker, and GitHub Codespaces

## Prerequisites

- Python 3.12
- Docker Engine with the Docker Compose plugin

## Local development

The local development setup runs PostgreSQL and Redis in Docker, and runs the
API with Python on your machine.

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. In `.env`, change the database and Redis hostnames from `postgres` and
   `redis` to `localhost`. For example:

   ```dotenv
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/logistics_db
   TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/logistics_test_db
   REDIS_URL=redis://localhost:6379/0
   ```

3. Start the database and Redis:

   ```bash
   docker compose -f .devcontainer/docker-compose.yml up -d postgres redis
   ```

4. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   ```

   On Windows PowerShell, activate it with:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

5. Apply database migrations and start the API:

   ```bash
   alembic upgrade head
   python -m uvicorn src.main:app --reload
   ```

The API is available at `http://localhost:8000`. Stop it with Ctrl+C. To stop
the supporting services, run:

```bash
docker compose -f .devcontainer/docker-compose.yml down
```

## GitHub Codespaces

Open the repository in a Codespace. The dev container starts the application
container, a PostgreSQL 16 service, and a Redis 7 service. The API container can
connect to PostgreSQL using `postgres` and Redis using `redis` as their hostnames
<<<<<<< HEAD
(both on their default ports). Python dependencies are installed after the
container is created.
=======
(both on their default ports). Redis is also forwarded to port 6379 in the
Codespace. Python dependencies, including the Redis client, are installed after
the container is created.
>>>>>>> parent of 3eb3436 (Merge pull request #1 from Benflow3/feature/ci-cd)

From the Codespaces terminal, apply migrations and start the API:

```bash
alembic upgrade head
python -m uvicorn src.main:app --reload --host 0.0.0.0
alembic upgrade head
python -m uvicorn src.main:app --reload --host 0.0.0.0
```

The development database credentials are `postgres` / `postgres`; do not use
these credentials outside local development.

## Documentation

With the API running, open the interactive API documentation at
[`http://localhost:8000/docs`](http://localhost:8000/docs). The alternative
ReDoc interface is at [`http://localhost:8000/redoc`](http://localhost:8000/redoc).

## API overview

- Authentication: `POST /api/v1/auth/register` and `POST /api/v1/auth/login`
- Orders: create with `POST /api/v1/orders/`; list available orders with
  `GET /api/v1/orders/available`; advance an order with
  `PATCH /api/v1/orders/{order_id}/accept`, `/pickup`, or `/deliver`
- Driver tracking: `POST /api/v1/driver/location`
- WebSocket: `/api/v1/ws/dispatch`
- Health checks: `GET /api/v1/health` and `GET /api/v1/health/ready`

## Documentation

With the API running, open the interactive API documentation at
[`http://localhost:8000/docs`](http://localhost:8000/docs). The alternative
ReDoc interface is at [`http://localhost:8000/redoc`](http://localhost:8000/redoc).

## API overview

- Authentication: `POST /api/v1/auth/register` and `POST /api/v1/auth/login`
- Orders: create with `POST /api/v1/orders/`; list available orders with
  `GET /api/v1/orders/available`; advance an order with
  `PATCH /api/v1/orders/{order_id}/accept`, `/pickup`, or `/deliver`
- Driver tracking: `POST /api/v1/driver/location`
- WebSocket: `/api/v1/ws/dispatch`
- Health checks: `GET /api/v1/health` and `GET /api/v1/health/ready`

## Tests

Tests use the separate `TEST_DATABASE_URL` from `.env`. Its database name must
contain `test` and must differ from `DATABASE_URL`. Start the local services
first (see [Local development](#local-development)), then create the test
database once:
contain `test` and must differ from `DATABASE_URL`. Start the local services
first (see [Local development](#local-development)), then create the test
database once:

```bash
docker compose -f .devcontainer/docker-compose.yml exec postgres createdb -U postgres logistics_test_db
```

Run the tests from the activated virtual environment:
Run the tests from the activated virtual environment:

```bash
python -m pytest
```
