# AI Chat — High-Level Design

## Goal and scope

Build a multi-user chat application where each user can manage multiple
conversations and supply their own model provider API key (BYOK). Use
PostgreSQL as the source of truth for users, conversations, and messages. Add
`pgvector` only when semantic search or retrieval is needed.

This is a starting design, not an implementation. Authentication, authorization,
and tenant isolation are required parts of the first multi-user release, not
later enhancements.

## Proposed shape

```text
User's browser
    ▼
Streamlit UI
    │ authenticated HTTPS / JSON or streamed response
    ▼
Python API (FastAPI)
    ├── Authentication / authorization
    ├── Chat service ── Provider adapter ── Model provider API
    └── Conversation repository ── PostgreSQL (+ optional pgvector)
```

- **Streamlit UI:** Collects prompts, displays a user's conversations, and
  provides the chat interface. Treat Streamlit session state as UI/session
  state, not as the source of identity or authorization.
- **FastAPI API:** Validates authenticated requests, coordinates provider
  calls, and owns conversation persistence. Derive the user identity from a
  verified login/session; never trust a `user_id` supplied by the UI. Keep
  provider and database logic out of route handlers.
- **Authentication:** The initial local login flow stores passwords as Argon2
  hashes using `pwdlib` and issues short-lived signed bearer tokens. The API
  verifies each token and loads the associated account; Streamlit session state
  is only a place to hold the token for the current UI session. Use HTTPS,
  protect the signing secret, and add rate limiting before deployment.
- **Provider adapter:** Wraps the model API so the chat flow does not depend on
  provider-specific details. The OpenAI SDK can connect to compatible endpoints,
  but provider features, request formats, and streaming behavior can differ.
- **PostgreSQL:** Stores conversations and messages as relational data.
  `pgvector` is an optional extension for embeddings and similarity search, not
  a replacement for storing the original messages.

## Request and storage flow

1. The user signs in, selects one of their conversations, and submits a prompt
   through Streamlit with their provider configuration.
2. The API verifies the user's identity and checks that the conversation
   belongs to that user before reading or writing it.
3. The API stores the user message, calls the provider, then stores the
   assistant response and relevant usage metadata.
4. The API returns the response; streaming can be added if the UI needs
   token-by-token output.

If semantic retrieval is introduced, generate an embedding for selected
messages or documents and store it alongside a reference to the source record.
Keep the original content and use normal relational queries for conversation
history.

## Initial data model

- **User:** `id`, `first_name`, `last_name`, `email`, password hash for local
  authentication, and `created_at`. Keep password hashes out of API responses.
- **Conversation:** `id`, `owner_id` (foreign key to User), `title`,
  `created_at`, `updated_at`.
- **Message:** `id`, `conversation_id`, `role`, `content`, `created_at`,
  optional `provider`, `model`, and usage fields.
- **Embedding (optional):** source message/document ID, embedding vector, and
  metadata needed to filter searches.

The initial SQLAlchemy models and Alembic migration live in `app/db/models.py`
and `migrations/versions/`. Index conversation ownership and message ordering.
Every conversation and message read/write must be scoped to the authenticated
owner, including lookups by ID. Consider PostgreSQL row-level security as
defense in depth, not a substitute for correct application authorization.

## BYOK security

- Never commit API keys, put them in source code, or include them in logs,
  traces, error messages, or analytics.
- For an initial BYOK design, ask for the key per session and keep it only in
  short-lived server-side session memory for the provider call. Do not put keys
  in PostgreSQL, source control, browser local storage, or shared/global
  Streamlit state.
- A backend receiving a key can read it while processing the request. Limit its
  lifetime, redact request data, and avoid logging request bodies. Ensure
  concurrent users cannot access one another's session state or keys.
- If offering saved keys later, first design encrypted-at-rest storage, key
  rotation/deletion, and strict access controls. Use HTTPS, authentication,
  authorization, rate limits, and per-user data isolation for deployment.

## Suggested development sequence

1. Add a Streamlit UI and FastAPI health endpoint with local configuration.
2. Choose an authentication approach and enforce verified identity and
   conversation ownership in the API from the start.
3. Start PostgreSQL; add migrations and persist users, conversations, and
   messages.
4. Implement one non-streaming provider flow with session-only BYOK, then test
   authorization boundaries, provider errors, and key redaction.
5. Add streaming, more providers, and embeddings only when a clear use case
   requires them.

## Growing from starter to intermediate

- Add automated tests around conversation ownership, provider failures, and
  persistence; use a disposable test database.
- Add migrations, request timeouts, bounded retries, and clear handling for
  provider rate limits and invalid keys.
- Track token usage and estimated cost without storing secrets or unnecessary
  prompt data.
- Test that one user cannot list, read, modify, or delete another user's
  conversations or messages.
- Keep Streamlit session state separate per signed-in user and avoid treating
  it as durable storage.
- Add pgvector retrieval only for a defined feature (for example, searching
  prior notes). Choose an embedding model and vector dimensions deliberately,
  and measure retrieval quality.
