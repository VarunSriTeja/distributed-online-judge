# Distributed Online Judge — Project Notes

## Final summary (after Phase 7 + submit UX upgrade)

Project status: **feature-complete for its stated scope**, all 7 planned phases done.

**Services** (`docker compose ps` after `docker compose up -d --build`):
- `db` — PostgreSQL 16
- `redis` — Redis 7 (Celery broker + result backend)
- `backend` — FastAPI on :8000
- `worker` — Celery worker; judges submissions via sibling Docker containers
- `frontend` — Vite dev server on :5173 (React + TypeScript SPA)

**Backend endpoints:**
- Auth: `POST /auth/signup`, `POST /auth/login`, `GET /auth/me`
- Problems (public): `GET /problems`, `GET /problems/{slug}`
- Admin (ADMIN only): `POST/PUT/DELETE /admin/problems[/{id}]`, `POST/GET /admin/problems/{id}/testcases`
- Submissions (auth required): `POST /submissions`, `GET /submissions/{id}` (owner/ADMIN), `GET /submissions/me`
- `GET /health`

**Frontend pages:** Signup, Login, Problem List, Problem Detail, Submit Code
(Monaco editor + inline result polling), Submission Detail (polls until done),
My Submissions, Admin Create Problem, Admin Add Test Case.

**Judge workflow:** submit → `QUEUED`/`PENDING` row + Celery task enqueued →
worker sets `RUNNING` → runs code against test cases one-by-one in a fresh,
network-disabled, memory-limited Docker container per test case (Python:
`python:3.12-alpine`; C++: compiled with `gcc:13`, `COMPILATION_ERROR` on
compile failure) → stops at first failure → `COMPLETED` (or `FAILED` only for
true infra errors) with final verdict/runtime_ms/memory_kb/error_message.

**Known limitations:** see the dedicated section below — most notably, the
Docker-socket-based sandbox is a local-dev pattern, not production-grade
isolation, and `memory_kb` is a placeholder, not a real measurement.

**Final verification commands:**
```bash
docker compose up -d --build
docker compose ps
curl http://localhost:8000/health
docker compose exec backend alembic upgrade head
docker compose exec backend pytest        # 29 passed
docker compose exec frontend npm run build
```

## Architecture

- **backend/**: FastAPI app (`app/main.py`), Pydantic settings (`app/core/config.py`), SQLAlchemy session/Base (`app/db/session.py`), Alembic migrations (`backend/alembic/`).
- **Database**: PostgreSQL, connected via `DATABASE_URL` built from env vars (`app/core/config.py`).
- **Queue**: Redis (broker + result backend) used by Celery (`app/workers/celery_app.py`) for submission judging.
- **Docker Compose**: `db` (Postgres), `redis`, `backend` (FastAPI, hot-reload via mounted volume), `worker` (Celery, same image/volume as backend + Docker socket + shared `judge_tmp` dir for sandboxed judging), `frontend` (Vite dev server, port 5173).
- **frontend/**: React + TypeScript + Vite SPA, plain CSS, Axios (`src/api/client.ts`), React Router (`src/App.tsx`), Monaco Editor for code input. Auth state via React Context (`src/context/AuthContext.tsx`), JWT stored in `localStorage`.

## Completed — Phase 1

- Backend folder structure, `requirements.txt`.
- FastAPI app with `GET /health` → `{"status": "ok"}`.
- SQLAlchemy engine/session setup, no models yet.
- Alembic configured (`alembic.ini`, `alembic/env.py`), no migrations yet (no models).
- Dockerfile for backend, `docker-compose.yml` wiring backend + Postgres + Redis.
- `.env.example`, `.gitignore`.
- Pytest test for `/health` using `TestClient`.

## Completed — Phase 2

- `User` model (`app/models/user.py`): id, name, email (unique), hashed_password, role (`USER`/`ADMIN` enum), created_at.
- Password hashing via passlib/bcrypt (`app/core/security.py`).
- JWT access tokens (pyjwt, HS256), configurable via `jwt_secret_key`/`jwt_algorithm`/`access_token_expire_minutes` in `app/core/config.py`.
- Endpoints (`app/api/auth.py`): `POST /auth/signup`, `POST /auth/login`, `GET /auth/me`.
- Dependencies (`app/api/deps.py`): `get_current_user` (decodes bearer token), `require_admin` (role check).
- Pydantic schemas (`app/schemas/user.py`): `UserCreate`, `UserResponse`, `LoginRequest`, `Token`.
- Alembic migration `a10e0772331a_create_users_table.py` — creates `users` table + unique index on `email`.
- Pytest: signup success/duplicate-email, login success/wrong-password, `/auth/me` with/without token (`tests/test_auth.py`, `tests/conftest.py` truncates `users` table before each test for isolation).

## Completed — Phase 3

- `Problem` model (`app/models/problem.py`): title, slug (unique), difficulty (`EASY`/`MEDIUM`/`HARD` enum), statement, input_format, output_format, constraints, sample_input, sample_output, created_by (FK→users.id), created_at, updated_at.
- `TestCase` model (`app/models/problem.py`): problem_id (FK→problems.id, `ON DELETE CASCADE`), input_data, expected_output, is_sample, is_hidden, created_at.
- Pydantic schemas (`app/schemas/problem.py`): `ProblemCreate`, `ProblemUpdate`, `ProblemResponse`, `TestCaseCreate`, `TestCaseResponse`.
- Public endpoints (`app/api/problems.py`): `GET /problems`, `GET /problems/{slug}` (404 if missing).
- Admin-only endpoints (`app/api/admin.py`, all behind `require_admin`): `POST /admin/problems` (400 on duplicate slug), `PUT /admin/problems/{id}`, `DELETE /admin/problems/{id}`, `POST /admin/problems/{id}/testcases`, `GET /admin/problems/{id}/testcases`.
- `ProblemResponse` never includes test cases, so hidden test cases are never exposed via public endpoints.
- Alembic migration `0166266fe239_create_problems_and_testcases_tables.py` — creates `problems` and `test_cases` tables with FKs and unique index on `slug`.
- Pytest (`tests/test_problems.py`): admin create, non-admin 403, public list, public get-by-slug, admin add/list testcases, duplicate slug rejected. `tests/conftest.py` extended to truncate `users`/`problems`/`test_cases` before each test, plus `admin_token`/`user_token` fixtures.
- **No admin-signup endpoint exists.** To create an admin user for manual testing: signup normally, then run
  ```sql
  UPDATE users SET role='ADMIN' WHERE email='<email>';
  ```
  via `docker exec <db-container> psql -U judge_user -d judge_db -c "..."`.

## Completed — Phase 4

- `Submission` model (`app/models/submission.py`): user_id (FK→users.id), problem_id (FK→problems.id), language (`python`/`cpp` enum), source_code, status (`QUEUED`/`RUNNING`/`COMPLETED`/`FAILED` enum), verdict (`PENDING`/`ACCEPTED`/`WRONG_ANSWER`/`TIME_LIMIT_EXCEEDED`/`RUNTIME_ERROR`/`COMPILATION_ERROR`/`INTERNAL_ERROR` enum), runtime_ms, memory_kb, error_message, created_at, updated_at.
- Pydantic schemas (`app/schemas/submission.py`): `SubmissionCreate`, `SubmissionResponse`.
- Endpoints (`app/api/submissions.py`, all require auth): `POST /submissions` (validates problem exists + language, creates QUEUED/PENDING row, enqueues Celery task), `GET /submissions/me` (own submissions, newest first), `GET /submissions/{id}` (owner or ADMIN only, else 403; 404 if missing).
- Celery app (`app/workers/celery_app.py`) — Redis broker + result backend, `include=["app.workers.judge_worker"]` so the worker process registers the task on startup (this import is required; without it the worker rejects the task as "unregistered").
- **Simulated judging** (`app/workers/judge_worker.py`, task `judge_submission`): opens its own DB session, sets status `RUNNING`, sleeps 1s, then sets status `COMPLETED` / verdict `ACCEPTED` with dummy `runtime_ms=42`, `memory_kb=1024`. No code is compiled or executed. On exception, sets status `FAILED` / verdict `INTERNAL_ERROR` with `error_message`.
- `worker` service added to `docker-compose.yml` — same backend image/volume, runs `celery -A app.workers.celery_app.celery_app worker --loglevel=info`.
- Alembic migration `9ed716712396_create_submissions_table.py` — creates `submissions` table with FKs to `users`/`problems`.
- Pytest (`tests/test_submissions.py`): create as authenticated user, reject unauthenticated (401), invalid problem id (404), invalid language (422), list own submissions ordered newest-first, owner can view own, other user gets 403, admin can view any. `tests/conftest.py` extended to truncate `submissions` too, and an autouse `mock_celery_delay` fixture monkeypatches `judge_submission.delay` so tests never touch Redis/Celery.

## Completed — Phase 5

- Real Docker-based judging, replacing Phase 4's simulated worker. New module `app/judge/`:
  - `verdict.py` — pure functions `normalize_output` (strip trailing whitespace per line, drop trailing blank lines) and `compare_outputs` (exact match after normalization). Fully unit-testable, no Docker dependency.
  - `sandbox.py` — runs one command inside a fresh, isolated Docker container via the `docker` Python SDK (`docker.from_env()`), talking to the **host** Docker daemon over the mounted socket ("Docker outside of Docker" / sibling-container pattern). Feeds stdin and captures stdout/stderr/exit code through files in a shared bind-mounted directory (not `docker attach`, which would need low-level socket handling). Container run with `network_disabled=True`, a `mem_limit`, and a client-side `container.wait(timeout=...)` — on timeout the container is killed and the call reports `timed_out=True`. Auto-pulls the image if not already cached.
  - `runner.py` — `judge(problem, test_cases, language, source_code)`: writes source to a per-submission temp dir (`/judge_tmp/<uuid>` in the worker, mirrored at the host path via `JUDGE_HOST_TMP_DIR`), then for `python` runs `python3 main.py` per test case; for `cpp` compiles with `g++ -O2` first (returns `COMPILATION_ERROR` on failure) then runs the binary per test case. Stops at the first test case that times out, crashes, or has mismatched output. Directory is always cleaned up (`finally`).
- `judge_worker.py` rewritten to call `app.judge.runner.judge(...)` instead of sleeping. Sets `RUNNING` before judging; on return, always sets `COMPLETED` with whatever verdict `judge()` produced (`ACCEPTED`/`WRONG_ANSWER`/`TIME_LIMIT_EXCEEDED`/`RUNTIME_ERROR`/`COMPILATION_ERROR`). `FAILED`/`INTERNAL_ERROR` is reserved for exceptions escaping `judge()` (infra failures — DB errors, Docker daemon unreachable, etc.), not for judging outcomes.
- `memory_kb` is a fixed placeholder (`1024`) — accurately measuring peak memory of a short-lived sibling container via `docker stats` is unreliable for fast-exiting processes and was out of scope for this phase (see limitations below).
- **Sibling-container volume sharing**: since the worker itself runs in a container, telling the host Docker daemon to bind-mount a directory for a *new* sandbox container requires the **host's absolute path**, not the worker's in-container path. Solved by bind-mounting `./backend/judge_tmp` into the worker at `/judge_tmp`, and passing `JUDGE_HOST_TMP_DIR=${PWD}/backend/judge_tmp` (resolved by `${PWD}` at `docker compose up` time) so `runner.py` can compute the correct host-side path for each submission's volume bind.
- `docker-compose.yml`: `worker` service gains `/var/run/docker.sock:/var/run/docker.sock`, `./backend/judge_tmp:/judge_tmp`, and `JUDGE_HOST_TMP_DIR`. `backend` service is unchanged.
- `requirements.txt`: added `docker==7.1.0` (Docker SDK for Python).
- `backend/judge_tmp/` created (gitignored except `.gitkeep`) as the shared exchange directory; always empty at rest since `runner.py` cleans up each submission's subdirectory.
- Pytest (`tests/test_judge.py`): `normalize_output`/`compare_outputs` — whitespace stripping, trailing blank lines, accepted/wrong-answer comparisons. No test touches Docker — the existing `mock_celery_delay` autouse fixture (`tests/conftest.py`) already prevents `judge_submission` from ever running inside the test suite.
- Manually verified end-to-end against a live worker + Docker socket: Python `ACCEPTED`, `WRONG_ANSWER`, `RUNTIME_ERROR` (with captured traceback in `error_message`); C++ `ACCEPTED` and `COMPILATION_ERROR` (with captured `g++` stderr).

## Completed — Phase 6

- New `frontend/` app: Vite + React + TypeScript + Axios + React Router, plain CSS (`src/index.css`), no UI/state libraries beyond what was requested.
- `src/api/client.ts` — Axios instance with `baseURL` from `VITE_API_BASE_URL` (default `http://localhost:8000`), request interceptor attaches `Authorization: Bearer <token>` from `localStorage` when present.
- `src/types.ts` — `User`, `Problem`, `TestCase`, `Submission` (+ `Difficulty`/`Language`/`SubmissionStatus`/`Verdict` unions) mirroring the backend Pydantic schemas.
- `src/context/AuthContext.tsx` — holds `token`/`user`/`loading`; on mount (or token change) calls `GET /auth/me` to hydrate `user` (needed for role-based nav/admin gating); `login()`/`logout()` write/clear `localStorage`.
- `src/components/ProtectedRoute.tsx` — redirects to `/login` if no token; renders "Admin access required." if `adminOnly` and the user isn't `ADMIN`.
- `src/components/NavBar.tsx` — Problems, My Submissions (if logged in), Admin: Create Problem / Admin: Add Test Case (if `ADMIN`), Login/Signup or Logout.
- Pages (`src/pages/`): `SignupPage`, `LoginPage`, `ProblemListPage` (`GET /problems`), `ProblemDetailPage` (`GET /problems/{slug}`), initial `SubmitCodePage` (language select + textarea, `POST /submissions`, redirects to the submission detail page; later upgraded to Monaco + inline result polling), `SubmissionDetailPage` (`GET /submissions/{id}`, polls every 1s via `setInterval` while `QUEUED`/`RUNNING`, stops on `COMPLETED`/`FAILED` or on error), `MySubmissionsPage` (`GET /submissions/me`, newest first per backend ordering), `AdminCreateProblemPage` (`POST /admin/problems`), `AdminAddTestCasePage` (`POST /admin/problems/{id}/testcases`).
- `frontend/Dockerfile` — `node:20-alpine`, `npm install`, runs `npm run dev` (Vite dev server, not a production build — this is a dev-mode container, matching the "functional MVP" scope).
- `docker-compose.yml`: new `frontend` service, port `5173:5173`, bind-mounts `./frontend:/app` with an anonymous `/app/node_modules` volume (so the container's installed dependencies aren't shadowed by the host mount), `VITE_API_BASE_URL=http://localhost:8000` (must be host-reachable since it's called from the user's browser, not from inside the Docker network).
- `backend/app/main.py` — added `CORSMiddleware` allowing `http://localhost:5173` (only backend change this phase).
- **No admin-signup endpoint** (unchanged since Phase 3) — the frontend has no such flow either; admin promotion is still direct SQL, then the admin must log out/in on the frontend so `AuthContext` re-fetches `/auth/me` with the updated role.
- Verified: `docker compose up -d --build` brings up all 5 services; `curl http://localhost:8000/health` OK; `curl http://localhost:5173/` returns the SPA shell (200); a CORS preflight (`OPTIONS /auth/login` with `Origin: http://localhost:5173`) returns `access-control-allow-origin: http://localhost:5173`; `npx tsc -b --noEmit` inside the frontend container reports no type errors; every page module transforms cleanly through the Vite dev server (no error overlays). Backend pytest still 29/29 after the CORS change.

## Completed — Phase 7

- **Frontend UX polish** (plain CSS only, no new libraries):
  - `src/components/Badge.tsx` — `VerdictBadge`, `StatusBadge`, `DifficultyBadge`, small colored pill labels (green/amber/red) styled via new `.badge*` classes in `index.css`.
  - `src/hooks/useProblemLookup.ts` — best-effort `problem_id -> Problem` map built from `GET /problems` (public, no new backend endpoint), used to show the real problem title (linked to its detail page) on `SubmissionDetailPage` and in the `MySubmissionsPage` table instead of a bare numeric id.
  - Loading and empty states added to `ProblemListPage` and `MySubmissionsPage` (`"Loading problems..."`, `"No problems yet."`, `"You haven't submitted anything yet."`), consistent `.loading`/`.empty-state` styling.
  - All forms (Signup, Login, Submit Code, Admin Create Problem, Admin Add Test Case) now disable their submit button and show an in-progress label (`"Submitting..."`, `"Logging in..."`, etc.) while the request is in flight, preventing double-submits.
  - `SubmissionDetailPage` shows a small "— refreshing every second..." hint while status is `QUEUED`/`RUNNING`.
  - `NavBar` gained a bold "Online Judge" brand link; `main` content width widened (800px → 960px) for the wider tables/forms.
  - No new backend APIs, no new dependencies, no global state library — all changes are presentational.
- **`docker-compose.yml`**: added `restart: unless-stopped` to `db`, `redis`, `backend`, `worker`, `frontend`.
- **`.gitignore`**: reviewed — already covered `node_modules/`, `frontend/dist/`, `__pycache__/`, `.pytest_cache/`, `.env`, and `backend/judge_tmp/*` (except `.gitkeep`); no changes needed.
- **Frontend production build verified**: `docker compose exec frontend npm run build` runs `tsc -b && vite build` successfully (101 modules, ~226KB JS / ~2KB CSS bundle) — confirms the codebase is production-buildable even though the Docker service itself runs the dev server.
- **README.md rewritten** to be GitHub-presentable: overview, features, tech stack, text architecture diagram, system workflow, folder structure, setup, sample problem + accepted Python/C++ solutions, API reference, manual verification checklist, known limitations, future improvements, and a screenshots placeholder section.
- **Full-stack re-verification after all changes**: `docker compose up -d --build` (5/5 services up) → `curl /health` OK → `pytest` 29/29 → `npm run build` OK → end-to-end curl flow (signup → promote admin → create problem + test case → submit Python → poll → `COMPLETED`/`ACCEPTED`) confirmed still working. Manual browser UI testing (done outside this session, per user confirmation): signup/login, Python `ACCEPTED`, Python `WRONG_ANSWER`, submission detail page, My Submissions page — all working.

## Completed — Frontend submit UX upgrade

- Added Monaco Editor to the frontend via `@monaco-editor/react` and `monaco-editor`.
- `SubmitCodePage` was redesigned from a simple textarea/redirect flow into a two-panel submit workspace:
  - Left panel: title, difficulty, statement, input format, output format, constraints, sample input, sample output.
  - Right panel: language selector (`python`/`cpp`), Monaco editor, submit button, and inline result panel.
- Added default starter code:
  - Python: reads two integers and prints their sum.
  - C++: reads two integers and prints their sum.
- Submit flow now stays on the same page. After `POST /submissions`, the page polls `GET /submissions/{id}` every 1 second until `COMPLETED` or `FAILED`.
- Result panel shows `status`, `verdict`, `runtime_ms`, `memory_kb`, and `error_message` without navigating away.
- Runtime/compile error messages now render in a full-width, preformatted error box so tracebacks and compiler output are readable.
- Added responsive plain-CSS layout: side-by-side panels on desktop, stacked panels on smaller screens.
- No backend files or APIs were changed for this upgrade.
- Verified with `npm run build` in `frontend/`.
- Docker note: because `docker-compose.yml` keeps an anonymous `/app/node_modules` volume for the frontend service, the running frontend container also needed `npm install` after adding Monaco packages; then the frontend container was restarted so Vite could re-optimize dependencies on `localhost:5173`.

## Completed — Documentation, screenshots, and GitHub publish update

- Updated `README.md` so it reflects the current Monaco-powered submit flow instead of describing Monaco as future work.
- Added GitHub-rendered screenshots under `docs/screenshots/`:
  - `problem-list.png`
  - `problem-detail.png`
  - `submit-code.png`
  - `submission-accepted.png`
  - `error-result.png`
  - `my-submissions.png`
- Replaced the README screenshot placeholder list with embedded image sections for Problem List, Problem Detail, Submit Code, Accepted Submission, Error Result, and My Submissions.
- Updated `PROJECT_NOTES.md` to document the submit UX upgrade, dependency changes, Docker frontend dependency note, and verification status.
- Added `frontend/package-lock.json` after installing Monaco dependencies so frontend installs are reproducible.
- Committed and pushed the completed update to GitHub:
  - Commit: `268bcc2 Improve submit experience with Monaco editor`
  - Branch: `main`
  - Remote: `origin` (`https://github.com/VarunSriTeja/distributed-online-judge.git`)

## Known limitations

- The frontend container runs Vite's **dev server**, not a production build — fine for local development; `npm run build` inside the container confirms a production bundle *can* be produced, but nothing serves it automatically.
- **Docker socket mount is a local-dev convenience, not production-safe isolation.** Mounting `/var/run/docker.sock` into the `worker` container gives it root-equivalent control over the *host's* Docker daemon (it can start/stop/inspect any container, not just judge sandboxes). This is fine for local development but a real deployment needs a proper isolated execution backend (e.g. gVisor/Kata, a dedicated judge VM, or a managed sandboxing service) — out of scope for this phase.
- `memory_kb` is always a placeholder (`1024`), not a real measurement.
- No CPU limit is enforced (only wall-clock timeout + memory limit); a submission could still busy-loop within the timeout window.
- First submission for a language pulls its image (`python:3.12-alpine` / `gcc:13`) if not already cached, which can take significantly longer than a normal judge run — this is a one-time cold-start cost per machine, not a steady-state characteristic.
- No `ulimit`-style restriction beyond Docker's own `mem_limit` and `network_disabled` — e.g. no explicit process-count or file-descriptor caps.

## Commands

```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
curl http://localhost:8000/health
docker compose exec backend alembic upgrade head
docker compose exec backend pytest
docker compose exec frontend npm run build
```

To add a new migration after changing models:
```bash
docker compose exec backend alembic revision --autogenerate -m "<message>"
docker compose exec backend alembic upgrade head
```

## Next steps (not planned / out of scope for this project)

All 7 planned phases are complete. If continued further, in rough priority order:

- Production-grade sandbox isolation (gVisor/Kata/managed sandbox) to replace
  the local Docker-socket sharing pattern.
- Real per-submission memory measurement (replace the `memory_kb` placeholder).
- Production frontend build + static hosting; CI/CD.
- Leaderboard, contests, plagiarism detection.
