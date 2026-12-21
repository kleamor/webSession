# Architecture and implementation decisions

## Request flow

Public catalog reads go from the browser to FastAPI. Authenticated mutations use Next.js Server Actions, which read the httpOnly `session` cookie and attach a bearer token on server-to-server calls. The browser never receives the JWT. FastAPI enforces role and ownership checks for REST and GraphQL.

## Access decisions

- Students can read only their own student profile and enrollments. Admins can read all student profiles and enrollment records.
- A request for another student's private record returns 404. This avoids confirming whether a student ID exists.
- Only admins can create, update, or delete courses and create student records. A student can enroll or cancel only their own enrollment.
- A course cannot be deleted while it has enrollments; the API returns 409.
- The browser receives a one-use, 30-second WebSocket ticket from a same-origin Next.js Route Handler. The API does not accept a JWT in the WebSocket URL.

## Security and operations

- Passwords use Argon2id through `pwdlib`. JWT access tokens expire after 15 minutes.
- Failed login attempts are limited to five per source IP in a 15-minute window. The current limiter is in process memory, so it is suitable only for the single API instance used by the local Docker setup. Multiple API instances require a shared counter such as Redis.
- WebSocket subscribers and tickets are also stored in process memory. A second API instance would not receive updates from mutations handled by the first; a shared broker such as Redis Pub/Sub or PostgreSQL `LISTEN`/`NOTIFY` is required for horizontal scaling.
- SQLAlchemy queries and Pydantic request models constrain inputs. API errors use Problem Details, including validation errors.
- PostgreSQL stores relational data. Docker Compose persists the database in a named volume. It runs Alembic migrations and creates local demo users when the API starts.

## AI

Embeddings are stored as `real[]` and compared in Python (small catalog, no pgvector). Mock mode is a hashed bag of words, so it matches shared words only. `SEARCH_MIN_SCORE=0.15` was tried in mock mode with: docker, testing, python, design, xylophone. Live mode needs its own threshold. The AI rate limit is in process memory.

## Current limitations

Video support is omitted from this submission scope. WebSocket counters work on a single API process. Live AI mode is untested with a real key; public deployment is not done.
