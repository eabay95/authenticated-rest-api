# Authenticated REST API

A task management REST API built with FastAPI,
SQLAlchemy, SQLite, and JWT authentication.

Project 17 of my 100-project software engineering roadmap.

## Features

- User registration and login
- Argon2 password hashing
- JWT-based authentication
- Protected REST API endpoints
- Task CRUD operations
- Resource ownership and authorization
- Pagination
- Pydantic input validation
- Automated unit and integration tests
- GitHub Actions continuous integration

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- PyJWT
- pwdlib
- Pydantic
- Pytest

## Installation

```bash
git clone https://github.com/eabay95/authenticated-rest-api.git
cd authenticated-rest-api

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

## Environment Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Set the generated value as SECRET_KEY in your .env file.

```env
DATABASE_URL=sqlite:///./tasks.db
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never commit the actual .env file.

## Running the Application

```bash
uvicorn app.main:app --reload
```

API documentation:

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Authentication |
|--------|----------|----------------|
| GET | /health | No |
| POST | /auth/register | No |
| POST | /auth/login | No |
| GET | /users/me | Yes |
| GET | /tasks | Yes |
| POST | /tasks | Yes |
| GET | /tasks/{id} | Yes |
| PUT | /tasks/{id} | Yes |
| DELETE | /tasks/{id} | Yes |

## Authentication

Register an account and log in to obtain a JWT access token.

For protected endpoints, send the token in the
Authorization header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Architecture

```text
Client
  |
FastAPI Routes
  |
Authentication and Authorization
  |
SQLAlchemy ORM
  |
SQLite Database
```

## Project Structure

```text
app/
├── config.py
├── database.py
├── dependencies.py
├── main.py
├── models.py
├── schemas.py
├── security.py
└── routes/
    ├── auth.py
    ├── users.py
    └── tasks.py

tests/
├── conftest.py
├── test_auth.py
├── test_schemas.py
├── test_security.py
└── test_tasks.py

.github/
└── workflows/
    └── ci.yml
```

## Testing

Run all tests:

```bash
python -m pytest -v
```

Run tests with code coverage:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Tests use isolated in-memory SQLite databases.

## Continuous Integration

GitHub Actions automatically installs dependencies,
runs the test suite, and enforces a minimum code
coverage threshold of 90%.

## Production Considerations

This is an educational project. Production deployment
would require HTTPS, rate limiting, database migrations,
secret management, and additional security monitoring.

## Future Improvements

- Refresh tokens
- Role-based access control
- PostgreSQL support
- Alembic migrations
- Docker containerization
- API rate limiting

## Author

Elias Abay

![CI](https://github.com/eabay95/authenticated-rest-api/actions/workflows/ci.yml/badge.svg)