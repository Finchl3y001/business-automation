## Database migrations

The application uses Alembic to manage database schema changes. Create a
revision after changing a SQLModel table, review the generated migration, then
apply it:

```bash
uv run alembic revision --autogenerate -m "describe the schema change"
uv run alembic upgrade head
```

For a new database, run `uv run alembic upgrade head`. If an existing database
was created with `SQLModel.metadata.create_all`, verify its schema matches the
initial migration before marking it as migrated with `uv run alembic stamp head`;
stamping does not create or alter tables.
