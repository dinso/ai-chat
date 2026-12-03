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

## Run the login flow locally

Install the requirements and apply the migrations as above. In a PowerShell
terminal, configure the API and start it:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/ai_chat"
$env:JWT_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))")
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second PowerShell terminal, start the Streamlit UI:

```powershell
$env:API_BASE_URL = "http://localhost:8000"
.\.venv\Scripts\python.exe -m streamlit run app\ui\main.py
```

Create an account with your first name, last name, email, and a password of at
least eight characters. Passwords are stored as Argon2 hashes. The API provides
registration/login (`POST /api/auth/register`, `POST /api/auth/login`) and
authenticated account endpoints at `GET /api/users/me`, `PATCH /api/users/me`,
and `DELETE /api/users/me`. The chat page is a UI shell; conversation and
message operations aren't implemented yet. For deployment, use HTTPS and a
securely managed, persistent `JWT_SECRET_KEY`.

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the high-level design and a
suggested development sequence. A local PostgreSQL setup is not included.
