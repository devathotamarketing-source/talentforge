# Alembic (Migrations)

This repo uses **Alembic** for schema migrations with **async SQLAlchemy** (`asyncpg`).

## Prerequisites

1. Ensure your `.env` contains `DB_URL` (or set it in your environment).
2. Make sure your DB is reachable.

## Common commands

Apply all migrations:

```bash
alembic upgrade head
```

See current migration version:

```bash
alembic current
```

Create a new migration after changing models:

```bash
alembic revision --autogenerate -m "describe your change"
```

Rollback one migration:

```bash
alembic downgrade -1
```


