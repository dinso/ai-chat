# ai-chat

## Getting started

This starter assumes a Streamlit UI, FastAPI backend, and PostgreSQL. Create a
virtual environment with [uv](https://docs.astral.sh/uv/) and install the
pinned dependencies:

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with
`.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`.

Set `DATABASE_URL` to your PostgreSQL connection string, then apply the initial
schema migration:

```bash
export DATABASE_URL="postgresql+psycopg://user:password@localhost:5432/ai_chat"
alembic upgrade head
```

In Windows PowerShell, set it with
`$env:DATABASE_URL = "postgresql+psycopg://user:password@localhost:5432/ai_chat"`.
The migrations create the users, conversations, and messages tables. The users
table includes optional `first_name`, `last_name`, and unique `email` fields.
Replace the example credentials with your local database credentials.

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the high-level design and a
suggested development sequence. The repository does not yet include a running
application or a local PostgreSQL setup.
