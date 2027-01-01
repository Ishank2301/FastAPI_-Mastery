# FastAPI practice engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-fastapi-practice.vercel.app/) · [API health](https://ishank-fastapi-practice.vercel.app/api/health)

The hosted service uses a private bearer key and PostgreSQL. The root example reads a local data file. Keep those two learning paths distinct and use only fictional labels. The milestones below cover the deployed service.

The tasks below are proposed work. Complete each phase’s checks before expanding the release.

## Phase 1 · Immediate hardening and technical debt

Handle storage failures and expose a stable record-list contract.

- [x] In `hosted/main.py`, validate `DATABASE_URL` and `PRACTICE_KEY` at startup. Replace the startup hook with a lifespan handler. Map database availability failures to a generic 503 and keep validation failures separate.
- [x] Add a hosted integration suite that uses a disposable PostgreSQL database. Cover missing authorization, blank labels, the 100-character boundary, malformed UUIDs and repeated deletes. Keep `test_main.py` for the independent root example.
- [x] Replace the fixed 100-row cutoff with cursor pagination ordered by creation time and UUID. Update `hosted/index.html` to load another page, preserve unsent edits after a transient error and prevent duplicate submits.

**Acceptance check** — A database outage after startup returns a sanitized 503. A list of 101 entries containing timestamp ties can be read exactly once across pages. A second delete returns 404.

**Phase 1 verification** — Two hosted tests against disposable PostgreSQL and the independent root suite passed. Tested timestamp ties across 101 rows, validation, access, deletion and a database outage.

## Phase 2 · Production infrastructure and CI/CD

Build and release only the hosted application.

- [x] Add a multi-stage Python 3.12 Dockerfile with a wheel builder and a non-root Uvicorn runtime. Restrict the image context to `hosted/` and exclude local examples, environment files and the JSON data file. Add Docker Compose with PostgreSQL readiness and a disposable test volume.
- [x] Create GitHub Actions jobs for Ruff, the root `python -m unittest` suite, a separate hosted PostgreSQL suite, OpenAPI contract checks and a browser create/read/delete test. Scan the built image for unintended files.
- [ ] Use isolated Neon stores and separate keys before opening previews. Deploy the hosted directory to Vercel and probe `/api/health` before promotion. Check rollback with the previous label schema.

**Acceptance check** — CI runs both services independently. A preview write is absent from production. A container restart preserves labels and the old client still parses the first page.

**Phase 2 implementation** — Docker uses a strict hosted-only context. CI validates the PostgreSQL suite and a mobile create, restart, read and delete flow. Environment isolation must be checked before preview writes.

## Phase 3 · Observability and benchmarking

Benchmark SQL operations and verify private inputs stay out of logs.

- [ ] Emit structured JSON logs with request IDs, route templates, HTTP status, SQL duration and result counts. Exclude headers, raw URLs, UUIDs, submitted labels and connection strings.
- [ ] Seed disposable tables with 100, 1,000 and 10,000 generated labels. Automate a create, list and delete benchmark. Publish p50 and p95 response times, error rates and query plans for the first and last pages.
- [ ] Check for regression against a baseline from the same runner. Track unauthorized requests separately from infrastructure errors.

**Acceptance check** — A seeded label does not appear in captured logs. A forced database timeout increases the availability error count while an invalid label only increments the validation count.

## Phase 4 · Advanced features

Add a guided editing exercise with conflict handling.

- [ ] Introduce an authenticated label update with a record version. Show the submitted version, current version and reload action on conflict in the learning UI.
- [ ] Build an interactive OpenAPI exercise from actual requests. Let the owner compare successful creation, validation, stale updates and deletion without displaying the authorization header.

**Acceptance check** — Two clients editing the same label see one saved change and one conflict. Reload resolves the conflict and the exercise leaves no test records.
