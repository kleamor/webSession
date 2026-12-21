# Course Catalog Labs

This repository contains the Course Catalog coursework and the final project implementation.

## Final project: local Docker run

```powershell
Copy-Item .env.example .env
docker compose up --build --wait
```

The committed environment values are for local development only. Replace them before any public deployment.

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- GraphQL: http://localhost:8000/graphql
- Health: http://localhost:8000/health

Local demo accounts: `admin@example.com` / `admin-demo-password` and `aigerim@example.com` / `aigerim-demo-pass`. Students can also create accounts at `/register`.

The current final-project work adds account registration, protected catalog mutations, student-owned enrollment views and cancellation, admin course management, live course counters, and a Docker Compose setup. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for access decisions and current limitations.

Lab 8 adds GraphQL alongside REST and two My courses pages for comparison.

Lab 9 adds JWT login, role and owner checks, GraphQL field permissions, and a
Next.js account page. The three optional improvements are on `lab9-extras`.

- `course-catalog-v2` - Next.js frontend from Lab 5.
- `course-catalog-api-v2` - FastAPI backend from Labs 5 and 7, now using PostgreSQL, SQLAlchemy, and Alembic.
- `course-catalog-db` - PostgreSQL schema, seed data, SQL queries, and database experiments from Lab 6.

## Run Lab 5

Start the API in `course-catalog-api-v2`, then start the frontend in
`course-catalog-v2`. The application uses `http://localhost:8000` for the API
and `http://localhost:3000` for the frontend.

## Run Lab 6

See `course-catalog-db/README.md` for the PostgreSQL role, database setup, and
commands for loading the schema, seed data, and queries.

## Run Lab 7

See `course-catalog-api-v2/README.md`. Create a local `.env` from
`.env.example`, install the Python requirements, then run `alembic upgrade head`
before starting FastAPI. The `.env` file is intentionally excluded from Git.

## Lab 9 — How to run

In PowerShell, from `course-catalog-api-v2`:

```powershell
Copy-Item .env.example .env
# Edit .env: set DATABASE_URL for your local PostgreSQL instance and generate
# a SECRET_KEY with: .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head
```

For a **new, empty database only**, run `psql -h localhost -U catalog_app -d
course_catalog -v ON_ERROR_STOP=1 -f seed.sql`, then
`.\.venv\Scripts\python.exe seed_users.py`. `seed.sql` resets the catalog and
users; never run it against a database whose data you want to keep. On an
existing Lab 8 database, migrate and run `seed_users.py` if the `users` table
is empty. This creates four demo accounts without changing courses or
enrollments. `seed_users.py` itself replaces the demo users, so run it only
when resetting those accounts is intended.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

In another terminal, from `course-catalog-v2`, set `API_URL=http://127.0.0.1:8000`
in `.env.local` and run `npm.cmd install` then `npm.cmd run dev`. Open
[the login page](http://localhost:3000/login), [the account page](http://localhost:3000/account),
[REST docs](http://localhost:8000/docs), or [GraphiQL](http://localhost:8000/graphql).
Demo account: `aigerim@example.com` / `aigerim-demo-pass`. The three other
accounts and passwords are in `seed_users.py`. `.env` and `.env.local` are ignored.

Checks from the API directory:

```powershell
.\.venv\Scripts\python.exe check_users.py
.\.venv\Scripts\python.exe try_auth.py
.\.venv\Scripts\python.exe try_tokens.py
.\.venv\Scripts\python.exe try_timing.py
.\.venv\Scripts\python.exe try_access.py
.\.venv\Scripts\python.exe try_errors.py
.\.venv\Scripts\python.exe try_graphql_access.py
.\.venv\Scripts\python.exe try_graphql.py
.\.venv\Scripts\python.exe try_n_plus_1.py
.\.venv\Scripts\python.exe scan_routes.py
.\.venv\Scripts\python.exe scan_graphql.py
.\.venv\Scripts\alembic.exe check
```

The checks give 4/4, 6/6, 9/9, 14/14, and 9/9 respectively. Run
`npm.cmd run build` from the frontend to check TypeScript and Next.js.

## Lab 9 — Access matrix

| Request | Anonymous | Student | Admin |
| --- | ---: | ---: | ---: |
| GET /courses | 200 | 200 | 200 |
| GET /me | 401 | 200 | 200 |
| GET /enrollments | 401 | 403 | 200 |
| POST /enrollments for own student ID | 401 | 201 | — |
| POST /enrollments for another student ID | 401 | 403 | 201 |

`try_access.py` checks all 14 meaningful cells using a temporary course and
removes its test records afterward. REST uses 401 for missing or invalid
credentials and 403 for a valid user without permission. GraphQL reports
field denials in `errors` (HTTP 200), while an invalid bearer token is
rejected before execution with HTTP 401.

## Lab 9 — Open spots

These are the eight open REST operations and eight open GraphQL fields found
by the scanners in this repository. The assignment deliberately leaves them
open for the access audit; the final project should apply its SEC-01 policy.

| Route or field | Verdict | How to close or limit it |
| --- | --- | --- |
| POST /auth/login | Open by design | Add rate limits by IP and account; avoid account enumeration. |
| GET / | Open by design | Keep as a public health message. |
| GET /courses | Open by design | Keep public, with pagination. |
| GET /courses/{course_id} | Open by design | Keep public. |
| POST /courses/{course_id}/like | Hole: anonymous counter inflation | Require a user and enforce one like per user. |
| GET /students | Hole: profiles and e-mails exposed | Require admin; return only needed fields. |
| POST /students | Hole: arbitrary profile creation | Require admin or a verified self-registration flow. |
| GET /stats/courses | Open by design for aggregate data | Keep public if aggregate values reveal no private data. |
| Query.courses | Open by design | Keep public with a limit. |
| Query.course | Open by design | Keep public. |
| Query.student | Hole: profile name and course list exposed | Require owner or admin at the root query. |
| Query.enrollments | Hole: everyone’s enrollments exposed | Require admin or filter to the current user. |
| Course.enrollments | Hole: course membership exposed | Require admin or return only aggregate count. |
| Student.enrollments | Hole: another student’s courses exposed | Require owner or admin on the field. |
| Mutation.enroll | Hole: anonymous enrollment | Apply the same owner/admin rule as REST before calling the service. |
| Mutation.likeCourse | Hole: anonymous counter inflation | Require a user and one like per user. |

`Student.email` is closed at the field level even when `Query.student` is open.
This prevents the e-mail from leaking through another GraphQL path; the name
and enrollment list are still visible until their own checks are added.

## Lab 9 — Threat table

| Area | Risk | Protection and check |
| --- | --- | --- |
| Login form | Account enumeration and guessing | Same 401 text and Argon2 dummy hash; `try_auth.py` 6/6 and `try_timing.py` medians 79.2/76.1 ms. Add distributed rate limiting for production. |
| Passwords and key | Plain password leak or forged JWT | Argon2id hashes, required 32+ character local `SECRET_KEY`; `check_users.py` 4/4. `.env` is ignored. |
| Token and role | Modified, expired, or unsigned token; stale role | PyJWT signature, required claims, issuer and DB user lookup; `try_tokens.py` 9/9. Role is read from DB each request. |
| Object permissions | A student enrolls another student | `can_access_student` and `require_admin`; `try_access.py` 14/14. `try_graphql_access.py` 9/9 shows field protection. |
| Cookie and Next.js | Forged session cookie | `httpOnly`, `secure`, `sameSite=lax`; `proxy.ts` checks presence and `verifySession()` verifies with API `/me`. |
| Logout and lifetime | Stolen JWT survives browser logout | Core expires it in 15 minutes; the bonus branch adds `token_version` to revoke all sessions. |

## Lab 9 — Experiment log

1. A missing or short `SECRET_KEY` fails Pydantic validation because the field is required with `min_length=32`. Argon2id hashes contain algorithm, parameters, salt and result; the same password creates different hashes. SHA-256 alone is too fast for password storage.
2. Forty failed logins in each group gave medians of 79.2 ms for an unknown address and 76.1 ms for a known one on this computer. Both verify an Argon2 hash.
3. `try_tokens.py` rejects all eight malformed or forged tokens and accepts one valid token (9/9). Changing `sub` or `alg` without a valid signature does not grant admin access.
4. Roles are checked from the current `users` row in `auth.py`; changing the DB role changes authorization on the next request without issuing a new JWT. The token carries only the user ID in the core version.
5. `try_access.py` shows 403 when Aigerim tries to enroll student 2. Removing the owner check would let that request reach `services.enroll`, a BOLA flaw.
6. `try_graphql_access.py` shows a denied foreign `Student.email` as `null` plus an error, preserving the allowed `name`. A guard only on `Query.students` would leave `Query.student` and nested paths open; a nonnullable e-mail would null the parent.
7. A cookie named `session` passes the quick `proxy.ts` check, but the account page calls `/me`; a forged JWT receives 401 and sends the visitor to `/login`.
8. The core frontend logout deletes the browser cookie, but a previously copied valid JWT remains usable until its 15-minute expiry. The bonus branch’s `/auth/logout-all` invalidates all earlier tokens for that user.

## Lab 9 — Decisions

The core version mirrors the assignment’s intended boundary: public catalog,
protected REST enrollment, and selected GraphQL fields. The scanners document
remaining gaps instead of concealing them. `UserOut` and GraphQL `UserType`
whitelist fields, so password hashes cannot appear in responses. The JWT
contains an ID, issuer, issue time, and expiry; role and student ownership
come from PostgreSQL. The frontend stores the JWT in an `httpOnly` cookie and
checks it beside account data, because presence of a cookie alone proves
nothing. The bonus branch contains independent improvements for a default
closed router, hash upgrades, and revocation of all sessions.

## Bonus (branch `lab9-extras`)

1. **Closed router by default.** Run `python bonus_closed_router.py` from
   the API directory. It mounts a temporary `/secret` route under
   `APIRouter(dependencies=[Depends(get_current_user)])`: anonymous access is
   401 with `WWW-Authenticate: Bearer`, a valid token gets 200. The regular
   server does not expose `/secret`. Student profiles, enrollment lists, and
   state-changing routes should eventually live in protected routers; the
   course catalog and login remain public by design.
2. **Upgrade old password hashes.** Run `python bonus_hash_upgrade.py`.
   A weak Argon2id hash with `m=1024,t=1,p=1` becomes the recommended
   `m=65536,t=3,p=4` at a correct login. A failed login does not change it,
   and a second correct login leaves it stable. The script restores Daniyar's
   original hash afterward. The upgrade happens at login because that is
   when the plain password is available. Inactive accounts retain their old
   hashes until their next successful login or a forced password reset.
3. **Log out on all devices.** Run `alembic upgrade head` on this branch,
   then `python bonus_logout_all.py`. Migration `0004` adds
   `users.token_version`. Every new JWT carries `ver`; `/auth/logout-all`
   increments the database value. An earlier token fails `/me` immediately
   (401), while a new login receives a working token. The script restores
   Aigerim's original version when done. This revokes every token for that
   account, not just one device. To expose this in the frontend, a separate
   “Log out everywhere” action would POST `/auth/logout-all` with the current
   bearer token, then delete the cookie. It adds a database lookup on each
   authenticated request, already needed here to load the role.

To switch back to `main`, run `alembic downgrade 0003` **before** checking
out that branch. `main` has no `token_version` column or `0004` migration.
