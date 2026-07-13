# Distributed Online Judge — Technical Deep-Dive & Interview Prep

## 1. What this project actually is

A self-built, Dockerized **online judge** (à la LeetCode/Codeforces): users sign up, browse
problems, write Python or C++ solutions in a Monaco-powered editor, submit them, and a backend
worker **actually compiles and executes the code inside isolated Docker containers** against
admin-defined test cases, returning a real verdict (`ACCEPTED`, `WRONG_ANSWER`,
`TIME_LIMIT_EXCEEDED`, `RUNTIME_ERROR`, `COMPILATION_ERROR`). It was built incrementally across
7 planned phases plus two polish passes, and is feature-complete for its stated scope — not a
"toy CRUD app," it has a real async execution pipeline and real sandboxing.

Five Docker Compose services: `db` (Postgres 16), `redis` (Celery broker + result backend),
`backend` (FastAPI), `worker` (Celery worker with Docker-socket access), `frontend` (Vite dev
server, React + TS).

---

## 2. Backend — FastAPI + PostgreSQL + SQLAlchemy + Alembic

**Layout** (`backend/app/`): `api/` (routers), `core/` (settings, security), `db/`
(engine/session), `models/` (SQLAlchemy ORM), `schemas/` (Pydantic), `judge/` (sandbox
execution engine), `workers/` (Celery).

### Auth — JWT + bcrypt, role-based access

- `User` model (`backend/app/models/user.py`): `id`, `name`, `email` (unique),
  `hashed_password`, `role` (`USER`/`ADMIN` Postgres enum), `created_at`.
- `security.py`: `passlib` bcrypt for hashing; `PyJWT` HS256 tokens with `sub` = user id and an
  `exp` claim (default 60 min, configurable via Pydantic `Settings`).
- `deps.py`: `get_current_user` decodes the bearer token via `OAuth2PasswordBearer`, loads the
  user by id, raises 401 on any `PyJWTError` or missing user. `require_admin` layers a role
  check (403 if not `ADMIN`) on top — this is the entire authorization model: two dependency
  functions, no separate RBAC framework, deliberately minimal.
- **No admin-signup endpoint by design** — admin promotion is a raw SQL
  `UPDATE users SET role='ADMIN'`. This is a genuine, documented scope decision (not an
  oversight): "I explicitly scoped out admin-bootstrapping since it wasn't part of the
  judging-pipeline problem I was solving."

### Data model — three real relations, not a flat schema

- **Problem ↔ TestCase**: one-to-many, `ON DELETE CASCADE` FK, `is_sample`/`is_hidden` flags.
  Crucially, `ProblemResponse` (the Pydantic response schema) never embeds test cases at all —
  hidden test cases can never leak through any public or even user-facing endpoint, only through
  the `require_admin`-gated `GET /admin/problems/{id}/testcases`. This is a genuine security
  boundary enforced at the schema layer, not just a query filter.
- **Submission**: FKs to both `user_id` and `problem_id`, stores the raw `source_code`, and
  separates **`status`** (infra lifecycle: `QUEUED → RUNNING → COMPLETED/FAILED`) from
  **`verdict`** (judging outcome: `PENDING/ACCEPTED/WRONG_ANSWER/...`). This separation is the
  single most important design decision in the schema — it means "the judge crashed"
  (`FAILED`/`INTERNAL_ERROR`) is structurally distinct from "the code was judged and got it
  wrong" (`COMPLETED`/`WRONG_ANSWER`). Naive judge implementations conflate these and can't tell
  infra failures apart from legitimate wrong answers.
- Alembic migrations are incremental, one per model addition — a clean, reviewable migration
  history rather than one big schema dump.

### API surface

`POST/GET /auth/*`, public `GET /problems`, `GET /problems/{slug}`, admin CRUD under
`/admin/problems`, and `/submissions` (`POST`, `GET /me`, `GET /{id}` with an owner-or-admin
check returning 403 otherwise). Every handler is a thin FastAPI function — Pydantic validates
input, SQLAlchemy does the query, no service-layer indirection. This is intentionally "boring"
layered architecture (router → schema → model), not over-engineered with repositories/use-cases
for a project this size.

---

## 3. The judging pipeline — the real engineering core

### 3.1 Async flow: FastAPI → Celery → Redis → Worker

`POST /submissions` does three things: validates the problem exists, inserts a `Submission` row
(`QUEUED`/`PENDING`), then calls `judge_submission.delay(submission.id)` — fire-and-forget into
Celery, backed by Redis as both broker and result backend. The HTTP response returns immediately
with the row; the frontend takes over via polling. This is a classic **decoupled
producer/consumer** pattern: the web tier never blocks on code execution, and the worker tier
can be scaled independently (more Celery workers = more concurrent judging, no backend
redeploy needed).

Operational gotcha worth knowing: `celery_app.py` passes
`include=["app.workers.judge_worker"]` — without that explicit import, the worker process never
registers the `judge_submission` task and Celery rejects it as "unregistered task" at runtime.
Task registration is import-time, not decorator-time-across-processes.

### 3.2 The worker task (`judge_worker.py`)

Opens its own DB session (workers are separate processes, so they can't share the FastAPI
request-scoped session), sets `RUNNING`, loads the `Problem` + all `TestCase`s ordered by id,
calls the pure `judge()` function, then writes back `status`, `verdict`, `runtime_ms`,
`memory_kb`, `error_message`. The `except` block is deliberately narrow in *effect* but broad in
*catch*: **any** exception escaping `judge()` (DB error, Docker daemon unreachable, unexpected
bug) is caught, rolled back, and mapped to `FAILED`/`INTERNAL_ERROR` — this guarantees a
submission never gets stuck in `RUNNING` forever from an infra fault, while judging outcomes
(wrong answer, TLE, etc.) never route through this path since `judge()` itself catches those and
returns them as normal `JudgeResult`s.

### 3.3 The sandbox — "Docker outside of Docker" (sibling containers)

This is the most interesting systems-design piece of the whole project.

**The problem**: the worker itself runs inside a Docker container. To execute untrusted user
code safely, you want a fresh, isolated container per execution — but the worker container
doesn't have Docker installed inside it in the "Docker-in-Docker" sense. Instead it's given the
**host's** Docker socket (`/var/run/docker.sock`) bind-mounted in. So when the worker calls
`docker.from_env()` (Docker SDK for Python) and asks for a new container, it's not creating a
nested container — it's asking the **host's** Docker daemon to create a new container **as a
sibling** of the worker's own container. This is the standard "Docker socket mounting" /
sibling-containers pattern, distinct from true DinD (which needs a privileged nested daemon).

**Why this matters for volume paths** (`sandbox.py`, `runner.py`): because the *new* sandbox
container is created by the **host** daemon, any bind mount requested for it must be a path **on
the host filesystem**, not a path inside the worker's own container. If the worker computed
`/judge_tmp/submission-xyz` (its own in-container path) and asked the host daemon to bind-mount
that, the host daemon would look for `/judge_tmp/submission-xyz` **on the host**, which doesn't
exist. The fix implemented here: `docker-compose.yml` bind-mounts `./backend/judge_tmp` into the
worker at `/judge_tmp`, **and** separately passes
`JUDGE_HOST_TMP_DIR=${PWD}/backend/judge_tmp` as an env var (resolved by the shell at
`docker compose up` time). `runner.py` then writes files using its own container path
(`/judge_tmp/...`) but tells the sandbox container to mount the **host-resolved** equivalent
path. Same physical directory, two different path strings depending on which container's
perspective you're in — a "hit this bug, had to reason about it" detail that separates following
a tutorial from understanding container filesystem namespacing.

**How I/O is exchanged** (rather than `docker attach`, which needs raw stream demuxing): stdin,
stdout, stderr and exit code are all passed via **files in the shared bind-mounted directory**.
The container's command is wrapped:
`{run_command} < stdin.txt > stdout.txt 2> stderr.txt; echo $? > exit_code.txt`. The Python SDK
just does `container.wait(timeout=...)` then reads the three files back off disk. This sidesteps
streaming/buffering complexity for a "run once, get a result" workload — a deliberate simplicity
trade-off: "I don't need live streaming for a judge, so files-over-shared-volume beats
attach-and-demux."

**Isolation controls actually applied**: `network_disabled=True` (no network egress),
`mem_limit="256m"`, and a **client-side** wall-clock timeout via `container.wait(timeout=...)` —
if that raises, the container is force-killed and flagged `timed_out=True`, mapped to
`TIME_LIMIT_EXCEEDED`. Images are auto-pulled if not cached (`python:3.12-alpine`, `gcc:13`).

**Per-language flow** (`runner.py`):

- **Python**: write `main.py`, run `python3 main.py` per test case, one fresh container per test
  case (not one container for all test cases — one test case's leftover state/crash can never
  contaminate the next).
- **C++**: write `main.cpp`, first run `g++ -O2 -o main main.cpp` in a separate 20s-timeout
  compile step (`COMPILATION_ERROR` immediately on non-zero exit or compile timeout, capturing
  `stderr` truncated to 2000 chars), then run the compiled binary per test case exactly like
  Python.
- **Fail-fast**: stops at the first test case that times out, non-zero-exits, or produces
  mismatched output.
- Output comparison (`verdict.py`) is a deliberately simple pure function: strip trailing
  whitespace per line, drop trailing blank lines, exact match. No smart whitespace-diffing, no
  floating-point tolerance — a scoping decision, and the kind of pure/no-Docker-dependency
  function that's trivially unit-testable (and is unit-tested).

### 3.4 Known, self-documented limitations

- **Docker-socket-based sandboxing is a local-dev pattern, not production-grade isolation.**
  Giving the worker the host socket gives it root-equivalent control over the *entire* host
  Docker daemon — a real deployment needs gVisor/Kata Containers, a dedicated judge VM, or a
  managed sandbox service (e.g. Firecracker microVMs, like actual Judge0/LeetCode-scale systems
  use). Explicitly documented, not hidden.
- `memory_kb` is a fixed placeholder (`1024`) — accurately measuring peak RSS of a short-lived,
  fast-exiting sibling container via `docker stats` is unreliable (the container often exits
  before a stats sample lands), and was explicitly scoped out.
- No CPU limit, only wall-clock timeout + memory limit — a submission could busy-loop within the
  time budget.
- Cold-start: first submission per language pulls the image if not cached.

---

## 4. Frontend — React + TypeScript + Vite

Plain CSS, Axios, React Router, Monaco — no Redux/Zustand/Query library, deliberately minimal
state management for a project this size.

- `client.ts`: single Axios instance, request interceptor injects `Authorization: Bearer
  <token>` from `localStorage` on every outgoing request.
- `AuthContext.tsx`: holds `token`/`user`/`loading` in React Context; on token change, calls
  `GET /auth/me` to hydrate `user` (this round-trip is what makes role-based nav/admin-gating
  possible without decoding the JWT client-side — the backend is the single source of truth for
  "who am I and what's my role"). `login()`/`logout()` just write/clear `localStorage` and let
  the effect re-fetch.
- `ProtectedRoute`: redirects to `/login` if no token, shows "Admin access required" if
  `adminOnly` and role mismatches.
- **Polling architecture** (both `SubmitCodePage` and `SubmissionDetailPage`):
  `window.setInterval(fetchSubmission, 1000)`, cleared via a `cancelled` flag + `clearInterval`
  in the effect cleanup, stopping automatically once `status` reaches `COMPLETED`/`FAILED`. The
  standard "cheap polling instead of WebSockets" trade-off for a judge that turns around in a few
  seconds: "WebSockets would be more elegant, but a 1s poll against a single-row lookup is
  simpler, and judging latency here is already low enough that push semantics buy little."
- **Monaco integration** (`SubmitCodePage.tsx`) is genuinely nontrivial, not just `<Editor />`
  out of the box: it manually configures `window.MonacoEnvironment.getWorker()` to point at the
  Vite-bundled `editor.worker?worker` (Monaco needs its own web worker for
  tokenization/IntelliSense, and Vite's default asset handling doesn't wire that up
  automatically), calls `loader.config({ monaco })` to make `@monaco-editor/react` use the
  locally-bundled `monaco-editor` package instead of fetching it from a CDN, and explicitly
  imports the `cpp`/`python` "basic-languages" contributions for syntax highlighting. This is
  exactly the kind of "the library docs make it look like one line but production bundling
  requires understanding the worker/loader architecture" detail worth walking through if asked
  about frontend build tooling.
- Starter code differs per language and the editor/language switch resets it; the two-panel
  layout (problem statement left, editor + live-result right) replaced an earlier plain-textarea
  -and-redirect flow — a deliberate UX iteration documented in `PROJECT_NOTES.md` as its own
  phase.

---

## 5. Testing & verification discipline

29 pytest tests across auth, problems/admin, submissions, and judge verdict logic
(`backend/tests/`). Notable patterns: `conftest.py` truncates all tables before every test
(`RESTART IDENTITY CASCADE`) for hard isolation, and an autouse `mock_celery_delay` fixture
monkeypatches `judge_submission.delay` so **no test ever touches Redis or Docker** — the
async/sandboxing side is verified manually end-to-end instead (documented explicitly per phase:
Python ACCEPTED/WRONG_ANSWER/RUNTIME_ERROR, C++ ACCEPTED/COMPILATION_ERROR, with real captured
stderr/tracebacks). Good interview talking point on **test boundaries**: pure logic (verdict
comparison, auth, CRUD) gets fast, isolated unit/integration tests; anything that needs a live
Docker daemon gets manual verification, because mocking Docker execution would test the mock,
not the sandbox.

---

## 6. If asked "what would you do differently at scale"

- Replace Docker-socket sibling containers with gVisor/Kata or Firecracker microVMs for real
  multi-tenant isolation.
- Real per-submission memory measurement (cgroup-based, not `docker stats` polling).
- Move from 1s HTTP polling to WebSockets/SSE if judging volume/latency demanded push semantics.
- Production Vite build served statically (currently the frontend container runs the dev
  server) + CI/CD.
- Rate-limiting/queue-priority so one user can't starve the worker pool.

---

## 7. Resume pointers

Full version (for a prominent "Key Projects" slot):

> **Distributed Online Judge** | *Self Project* | *FastAPI, PostgreSQL, Celery, Redis, Docker,
> React, TypeScript* (2026)
> - Architected a full-stack, Dockerized online judge with JWT-authenticated role-based access
>   (USER/ADMIN), asynchronous submission judging via **Celery + Redis**, and a
>   **PostgreSQL/SQLAlchemy/Alembic** schema separating infra status from judging verdict across
>   6 outcome states
> - Built a sandboxed code-execution engine using the **Docker SDK** to launch isolated,
>   network-disabled, memory-capped sibling containers per test case for Python and C++, solving
>   host/container path-resolution issues inherent to Docker-socket-based (sibling-container)
>   sandboxing
> - Implemented per-language judging pipelines (compile-then-run for C++, direct execution for
>   Python) with fail-fast test case evaluation, wall-clock timeout enforcement, and structured
>   verdicts (**ACCEPTED, WRONG_ANSWER, TLE, RUNTIME_ERROR, COMPILATION_ERROR**)
> - Developed a **React/TypeScript/Vite** frontend with a Monaco-editor-powered submission
>   workspace, live polling-based result updates, and role-gated admin problem/test-case
>   management
> - Shipped with a 29-test **Pytest** suite, Docker Compose orchestration of 5 services, and full
>   CI-style manual verification checklist; documented architecture and known
>   production-hardening gaps (sandbox isolation, memory measurement)

Shorter version (3-bullet slot):

> - Built a distributed online judge (**FastAPI, PostgreSQL, Celery, Redis, Docker,
>   React/TypeScript**) executing untrusted Python/C++ submissions in isolated, network-disabled
>   Docker sandboxes via asynchronous Celery workers
> - Designed a JWT-authenticated, role-based API with a status/verdict-separated submission
>   schema and fail-fast per-test-case judging
>   (ACCEPTED/WRONG_ANSWER/TLE/RUNTIME_ERROR/COMPILATION_ERROR)
> - Built a Monaco-powered React frontend with live submission-status polling, backed by a
>   29-test Pytest suite and 5-service Docker Compose deployment

**Placement note**: this project demonstrates **systems/infra depth** (queues, sandboxing,
container networking) distinct from the RAG/agent/CV-heavy work dominating the rest of the
resume — worth keeping it visible rather than folding it under "Other Projects," since it's good
counter-evidence to "only does ML projects" in an SDE-track interview.
