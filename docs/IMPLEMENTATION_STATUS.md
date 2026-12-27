# EvalX 2.0 implementation status

Last updated: 2026-12-09. This is a work-in-progress checkpoint, not a production-readiness claim.

| Phase | Status | Evidence and remaining work |
| --- | --- | --- |
| 1. Analysis | Completed | See `PHASE1_VERIFIED_AUDIT.md` and `PHASE1_VERIFIED_MIGRATION_PLAN.md`. Legacy source restored from upstream commit `9cbf348`. |
| 2. Frontend | In progress | Next.js overview shell exists; full pages, accessibility, themes and live APIs remain. Compose build and service validation are pending. |
| 3. Backend and identity | Started | Registration, login, refresh rotation, logout and current-user endpoints have SQLite integration coverage. Workspaces, isolation, encrypted credential persistence, rate limiting, CRUD and live PostgreSQL authentication tests remain. |
| 4. Providers | Started | Internal Ollama discovery and generation adapter has mocked tests; it is not exposed through the API and has not been tested against a real Ollama service. Other providers, authorization and SSRF enforcement remain. |
| 5. Evaluation | Started | Normalized exact match and reproducible bootstrap summaries have unit tests. Integrate legacy scoring safely, real benchmarks and durable worker orchestration. |
| 6. Analytics and reports | Started | A tested internal accuracy ranking rejects incompatible configuration fingerprints. Persistence, API, charts, cost analytics and reports remain. |
| 7. Security and monitoring | Started | Internal dataset parser enforces UTF-8, size, row, schema and ID limits; no upload endpoint exists yet. Complete security controls and optional monitoring. |
| 8. QA | Started | Unit tests cover scoring, provider mocks, security primitives and dataset validation. Add integration, frontend and end-to-end tests. |
| 9. Delivery | In progress | Compose and partial README exist; CI, complete docs and successful full-stack validation remain. |

## Verified checks

- Legacy scoring tests: 3 passed previously in the restored source tree.
- Health unit test plus legacy tests: 4 passed previously.
- Initial migration generated PostgreSQL SQL offline; it has not been applied to a running PostgreSQL database.
- Frontend dependency audit previously reported zero vulnerabilities after the PostCSS override; rerun after dependency changes.
- Current frontend production build completed and its `npm ci` audit reported zero vulnerabilities. Current backend image build was still downloading dependencies at the last check.
- Current `py -m pytest backend/tests/test_health.py tests/test_scoring.py -q`: 4 passed; `docker compose config --quiet` succeeded.
- Existing containers responded on 2026-12-09: frontend HTTP 200, API health reports database and Redis OK, and Celery inspect ping returned pong. The database had no tables. The running backend was an older image without Alembic; migration remains unapplied while the newer image builds.
- Startup configuration validation test added; focused health and legacy suite: 5 passed.
- The rebuilt Compose stack started successfully. Frontend returned HTTP 200, API health reported PostgreSQL and Redis OK, and the Celery worker answered `inspect ping`. The initial `0001_users` migration was applied to the previously empty development database; `alembic current` reports head and the expected tables exist. No downgrade was run.
- Credential encryption helper tests and existing health/legacy tests: 7 passed locally. The new `cryptography` dependency has not yet been built into the Docker image; credential storage and APIs are not implemented.
- Argon2 and access-token primitive tests added; `py -m pytest backend/tests tests/test_scoring.py -q` reports 9 passed locally. These primitives are not connected to login or authorization endpoints and the updated dependencies are not yet in the running image.
- Added refresh-session model and `0002_refresh_sessions` migration, plus random refresh-token generation and SHA-256 digest helpers. Offline migration SQL generated successfully and the focused/legacy test suite reports 10 passed. Rotation, revocation endpoints and live migration verification remain outstanding.
- Added internal Ollama adapter, normalized exact match and seeded bootstrap summaries. Focused/legacy suite: 14 passed locally. Provider traffic was mocked; these functions are not connected to evaluation runs or UI. The Ollama endpoint must remain administrator-configured until SSRF controls are implemented.
- Added a comparison utility using actual correct/sample counts with strict configuration fingerprint matching. Focused and legacy tests: 16 passed locally. No leaderboard API or persisted data integration exists yet.
- Added bounded CSV/JSONL dataset validation and invalid-input tests. Focused and legacy tests: 23 passed locally. No dataset upload API, persistence or user isolation exists yet.
- Added authentication routes and a SQLite integration test for registration, login failures, refresh rotation and logout. Focused and legacy tests: 24 passed locally. Configure `JWT_SECRET_KEY` and apply `0002_refresh_sessions` before using authentication. These routes lack rate limiting and have not been validated against PostgreSQL; do not expose publicly.

## Resume point

1. Implement Phase 3 authentication, workspace isolation, encrypted credentials and CRUD with tests before exposing those features.
2. Test migration rollback only against an isolated disposable database, preserving the existing development volume.
3. Continue phases in order; record actual checks and blockers here. Remove Streamlit only when its replacement is ready.

Do not represent placeholder UI as working evaluations. Do not execute model-generated code on the host.
