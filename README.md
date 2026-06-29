# Backend Boilerplate (FastAPI)

Production-ready FastAPI backend boilerplate with JWT auth, async SQLAlchemy, Alembic migrations, and Docker.

## Features

- **FastAPI** with auto-generated OpenAPI docs at `/docs`
- **Layered architecture** — routes → services → repositories → database
- **Async SQLAlchemy 2.0** + PostgreSQL
- **JWT authentication** — access + refresh tokens
- **Alembic** database migrations
- **Docker Compose** for local development
- **pytest** integration tests

## Quick start

### 1. Environment setup

```bash
cp .env.example .env
```

Generate a secret key and set `SECRET_KEY` in `.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

pip install -e ".[dev]"
```

### 3. Start PostgreSQL

```bash
docker compose up db -d
```

### 4. Run migrations

```bash
alembic upgrade head
```

### 5. Start the API

```bash
uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for interactive API documentation.

### Full stack with Docker

```bash
docker compose up --build
```

## API endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/v1/health` | — | Health check |
| POST | `/api/v1/auth/register` | — | Register new user |
| POST | `/api/v1/auth/login` | — | Login (OAuth2 form) |
| POST | `/api/v1/auth/refresh` | — | Refresh access token |
| GET | `/api/v1/auth/me` | User | Current user profile |
| GET | `/api/v1/users/me` | User | Get own profile |
| PATCH | `/api/v1/users/me` | User | Update own profile |
| GET | `/api/v1/users/` | Superuser | List users |
| GET | `/api/v1/users/{id}` | Superuser | Get user by ID |

## Project structure

```
app/
├── api/           # Route handlers (thin layer)
├── core/          # Config, security, exceptions
├── db/            # Database engine and session
├── models/        # SQLAlchemy ORM models
├── schemas/       # Pydantic request/response models
├── repositories/  # Data access layer
├── services/      # Business logic
└── main.py        # App factory
```

## Development

```bash
# Run tests
pytest

# Lint
ruff check .

# Create a new migration after model changes
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Adding a new resource

1. Create model in `app/models/`
2. Create Pydantic schemas in `app/schemas/`
3. Create repository in `app/repositories/`
4. Create service in `app/services/`
5. Create router in `app/api/v1/endpoints/`
6. Register router in `app/api/v1/router.py`
7. Generate and run Alembic migration
