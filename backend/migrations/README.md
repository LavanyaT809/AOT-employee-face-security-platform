# Database migrations

The database schema is versioned with Alembic. Run commands from the project root.

```powershell
# Apply all pending migrations
.\.venv\Scripts\python.exe -m alembic upgrade head

# Show the installed revision
.\.venv\Scripts\python.exe -m alembic current

# Roll back one revision (development only)
.\.venv\Scripts\python.exe -m alembic downgrade -1
```

Set `DATABASE_URL` in `.env` before running a migration. SQLite is the local
default. Production deployments should use a dedicated PostgreSQL database and
run `alembic upgrade head` as a controlled release step.
