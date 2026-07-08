# Distributed Online Judge

A full-stack, Dockerized online judge: users submit Python/C++ solutions to
programming problems, and a Celery worker compiles/runs the code inside
isolated Docker containers, checking it against admin-defined test cases —
similar in spirit to LeetCode/Codeforces, built from scratch as a resume/SDE
project.

## Overview

- **Backend**: FastAPI + PostgreSQL + SQLAlchemy + Alembic, JWT auth with
  USER/ADMIN roles.
- **Judging**: Celery + Redis queue; a worker launches sibling Docker
  containers to compile/run submitted code with no network access, a memory
  limit, and a per-test timeout.
- **Frontend**: React + TypeScript + Vite SPA (plain CSS, Axios, React
  Router) for signup/login, browsing problems, submitting code, and tracking
  submission status.
- Built incrementally over 7 phases (see `PROJECT_NOTES.md` for the full
  history and architecture decisions behind each one).

## Features

- JWT-based signup/login with USER and ADMIN roles.
- Admin-only problem and test-case management (create/update/delete
  problems, add hidden/sample test cases).
- Public problem list and detail pages.
- Monaco-powered code submission in Python or C++, queued and judged
  asynchronously with inline result polling on the submit page.
- **Real Docker sandbox judging** — no simulated results: submitted code is
  actually compiled/run against every test case, in an isolated container,
  per test case.
- Verdicts: `ACCEPTED`, `WRONG_ANSWER`, `TIME_LIMIT_EXCEEDED`,
  `RUNTIME_ERROR`, `COMPILATION_ERROR`, `INTERNAL_ERROR`.
- Live submission status page that polls until judging finishes.
- "My Submissions" history, newest first.

## Tech stack

| Layer          | Technology                                      |
|----------------|--------------------------------------------------|
| Backend        | FastAPI, Pydantic, SQLAlchemy 2.0, Alembic        |
| Database       | PostgreSQL                                        |
| Queue          | Redis + Celery                                    |
| Sandbox        | Docker SDK for Python (sibling containers)        |
| Auth           | JWT (PyJWT) + bcrypt (passlib)                    |
| Frontend       | React, TypeScript, Vite, Axios, React Router, Monaco Editor |
| Testing        | Pytest                                            |
| Orchestration  | Docker Compose                                    |

## Architecture

```
┌─────────────┐      HTTP       ┌──────────────┐
│  Frontend   │ ───────────────▶│   Backend    │
│ React + Vite│ ◀─────────────── │  (FastAPI)   │
│ :5173       │     JSON/JWT     │  :8000       │
└─────────────┘                 └──────┬───────┘
                                        │ SQLAlchemy
                                        ▼
                                 ┌──────────────┐
                                 │ PostgreSQL   │
                                 │   :5432      │
                                 └──────────────┘
                                        ▲
                                        │ reads/writes submission rows
                                        │
┌─────────────┐   enqueue task   ┌──────┴───────┐
│   Backend   │ ───────────────▶ │    Redis     │
│  (FastAPI)  │                  │   :6379      │
└─────────────┘                  └──────┬───────┘
                                        │ Celery
                                        ▼
                                 ┌──────────────┐      docker.sock       ┌───────────────────┐
                                 │    Worker    │ ─────────────────────▶ │  Host Docker daemon │
                                 │   (Celery)   │   (sibling containers) │  sandbox containers │
                                 └──────────────┘                        │  python:3.12-alpine  │
                                                                         │  gcc:13              │
                                                                         └───────────────────┘
```

## System workflow

1. User signs up / logs in → backend returns a JWT.
2. Admin creates a problem and its test cases (some `is_sample`, some
   `is_hidden`).
3. User opens a problem, writes code in the Monaco editor, and submits it →
   backend creates a `Submission` row (`QUEUED` / `PENDING`) and enqueues a
   Celery task.
4. The `worker` container picks up the task:
   - loads the submission, problem, and all test cases,
   - sets status `RUNNING`,
   - for **Python**: writes `main.py`, runs it in a fresh `python:3.12-alpine`
     container per test case, piping `input_data` via stdin;
   - for **C++**: writes `main.cpp`, compiles with `g++ -O2` in a `gcc:13`
     container (returns `COMPILATION_ERROR` immediately on failure), then
     runs the binary per test case;
   - stops at the first test case that times out, crashes, or produces the
     wrong output;
   - writes back `status=COMPLETED` (or `FAILED` only for true infra
     errors), the final `verdict`, `runtime_ms`, and `memory_kb`.
5. The frontend polls `GET /submissions/{id}` every second until `COMPLETED`
   or `FAILED`, then shows the result.

## Folder structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers: auth, problems, admin, submissions
│   │   ├── core/         # settings, security (JWT/bcrypt)
│   │   ├── db/           # SQLAlchemy engine/session/Base
│   │   ├── judge/        # verdict comparison, Docker sandbox, judge runner
│   │   ├── models/       # SQLAlchemy models (User, Problem, TestCase, Submission)
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── workers/      # Celery app + judge_submission task
│   │   └── main.py       # FastAPI app + CORS + router wiring
│   ├── alembic/          # migrations
│   ├── tests/            # pytest suite (29 tests)
│   ├── judge_tmp/        # shared scratch dir for sandbox runs (gitignored)
│   └── Dockerfile
├── frontend/
│   └── src/
│       ├── api/          # Axios client
│       ├── components/   # NavBar, ProtectedRoute, Badge
│       ├── context/      # AuthContext (JWT in localStorage)
│       ├── hooks/        # useProblemLookup
│       └── pages/        # Signup, Login, Problems, Submit, Submissions, Admin
├── docker-compose.yml
├── README.md
└── PROJECT_NOTES.md
```

## Setup

```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
```

- **Backend**: http://localhost:8000 (health check: `curl http://localhost:8000/health`)
- **Frontend**: http://localhost:5173

Run database migrations (first time / after model changes):
```bash
docker compose exec backend alembic upgrade head
```

Run the backend test suite:
```bash
docker compose exec backend pytest
```

Frontend production build check (the `frontend` service itself runs Vite's
**dev server**, which is fine for local development; use this to confirm the
app also builds cleanly for production):
```bash
docker compose exec frontend npm run build
```

## Admin access

There is no admin-signup endpoint by design (out of scope for this project).
Promote any signed-up user to `ADMIN` directly in the database:
```bash
docker exec <db-container-name> psql -U judge_user -d judge_db \
  -c "UPDATE users SET role='ADMIN' WHERE email='<email>';"
```
(Find `<db-container-name>` with `docker compose ps`, typically the compose
project name + `-db-1`.) If using the frontend, log out and back in
afterwards so it re-fetches the updated role.

## Sample problem setup (curl)

Signup + login + promote to admin, then:
```bash
curl -X POST http://localhost:8000/admin/problems \
  -H "Content-Type: application/json" -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -d '{
    "title": "Sum Two Numbers",
    "slug": "sum-two",
    "difficulty": "EASY",
    "statement": "Read two integers a and b and print a + b.",
    "input_format": "Two space-separated integers on one line.",
    "output_format": "A single integer: their sum.",
    "constraints": "-1000 <= a, b <= 1000",
    "sample_input": "2 3",
    "sample_output": "5"
  }'

curl -X POST http://localhost:8000/admin/problems/1/testcases \
  -H "Content-Type: application/json" -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -d '{"input_data":"2 3","expected_output":"5","is_sample":true,"is_hidden":false}'

curl -X POST http://localhost:8000/admin/problems/1/testcases \
  -H "Content-Type: application/json" -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -d '{"input_data":"10 20","expected_output":"30","is_sample":false,"is_hidden":true}'
```

## Sample accepted solutions

For the "Sum Two Numbers" problem above.

**Python:**
```python
a, b = map(int, input().split())
print(a + b)
```

**C++:**
```cpp
#include <iostream>
int main() {
    int a, b;
    std::cin >> a >> b;
    std::cout << (a + b) << std::endl;
    return 0;
}
```

Submit via curl:
```bash
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" -H "Authorization: Bearer <TOKEN>" \
  -d '{"problem_id":1,"language":"python","source_code":"a,b=map(int,input().split())\nprint(a+b)"}'

curl http://localhost:8000/submissions/1 -H "Authorization: Bearer <TOKEN>"
curl http://localhost:8000/submissions/me -H "Authorization: Bearer <TOKEN>"
```

## API reference

**Auth**
- `POST /auth/signup` — create a USER account
- `POST /auth/login` — returns a JWT access token
- `GET /auth/me` — current user profile

**Problems (public)**
- `GET /problems` — list all problems
- `GET /problems/{slug}` — problem detail

**Admin (require ADMIN role)**
- `POST /admin/problems`, `PUT /admin/problems/{id}`, `DELETE /admin/problems/{id}`
- `POST /admin/problems/{id}/testcases`, `GET /admin/problems/{id}/testcases`

**Submissions (require auth)**
- `POST /submissions` — submit code, enqueues judging
- `GET /submissions/{id}` — owner or ADMIN only
- `GET /submissions/me` — your own submissions, newest first

## Manual verification checklist

1. [ ] Signup and login on http://localhost:5173
2. [ ] Promote that user to ADMIN via SQL, log out/in
3. [ ] Create a problem (Admin: Create Problem)
4. [ ] Add at least one sample and one hidden test case (Admin: Add Test Case)
5. [ ] As a normal user, submit an accepted Python solution → see `ACCEPTED`
6. [ ] Submit an intentionally wrong Python solution → see `WRONG_ANSWER`
7. [ ] Submit an accepted C++ solution → see `ACCEPTED`
8. [ ] Check **My Submissions** — all attempts listed, newest first

## Known limitations

- **Local-dev sandboxing only.** The worker talks to the **host** Docker
  daemon via a mounted socket (`/var/run/docker.sock`) to launch sibling
  containers. This gives the worker root-equivalent control over the host's
  Docker daemon — acceptable for local development, **not** a production-safe
  isolation boundary (a real deployment would need gVisor/Kata, a dedicated
  judge VM, or a managed sandboxing service).
- `memory_kb` is a fixed placeholder (`1024`), not a real per-submission
  measurement.
- No CPU limit is enforced, only a wall-clock timeout and a memory limit.
- First submission per language pulls its Docker image
  (`python:3.12-alpine` / `gcc:13`) if not already cached — noticeably
  slower than subsequent submissions.
- No admin-signup flow; admin promotion is manual SQL.
- Frontend Docker service runs Vite's dev server, not a production build.
- No leaderboard, contests, or plagiarism detection (out of scope by design).

## Future improvements

- Production-grade sandbox isolation (gVisor/Kata/managed sandbox).
- Real memory measurement per submission.
- Leaderboard and contest support.
- Production frontend build + static hosting; CI/CD.

## Screenshots

### Problem List

![Problem list page](docs/screenshots/problem-list.png)

### Problem Detail

![Problem detail page](docs/screenshots/problem-detail.png)

### Submit Code

![Submit code page with Monaco editor](docs/screenshots/submit-code.png)

### Accepted Submission

![Submission accepted result](docs/screenshots/submission-accepted.png)

### Error Result

![Runtime or compile error output](docs/screenshots/error-result.png)

### My Submissions

![My Submissions page](docs/screenshots/my-submissions.png)
