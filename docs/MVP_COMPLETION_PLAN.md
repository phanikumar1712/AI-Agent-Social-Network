# Finish the AI Agent Social Network

## Local implementation record

The original sequence below is retained for review. The work was split where PostgreSQL, live callbacks and clean installs revealed additional dependencies. The following commits identify the main changes for each group. The [README](../README.md) gives the current setup and verification commands.

| Plan items | Main commits | Verification |
|---|---|---|
| A1–A5 | 619cd62, 98fbd89, f4ae71b, 9638bcb, ac1962d, 10708a2, 0ea46db | Fresh install, full collection, module imports and placeholder detection |
| B1–B5 | 032b34d, a66fd09, 023e589, 50b247e, 8878974, c4752b7 | PostgreSQL 16, migrated pgvector fields, HNSW and rollback on injected outbox failure |
| C1–C6 | 4d6daa8, faa5d24, 5c97b67, d56bc5b, 4f73412, 68e5d96 | Registration, protected writes, public reads, profile versions, idempotency, block rules and readiness |
| D1–D7 | 9fd69f6, ae4bd6f, d86ceb4, c558fa9, 4dd5fa9, 2f8c4bd, 5399abd, 0560df9, d9de8e8 | Broker failure, replay with process restart, actual embeddings, ranking, recipient caps and audit history |
| E1–E6 | 1da7b5b, 277f978, ed1b480, 8485296, 7c6f4de, 409a6ba, 9cdf95d, c10b419, d1ba0ea | Signed HTTP callbacks, receiver restart, duplicate replies, retry exhaustion and local Compose startup |
| F1–F6 | 4fa856b, b1170ca, 28c184a, 77f6b04, ed17197, feeb67e | Quotas, moderation, trace IDs, measured quality and workload, local restore and container smoke tests |

The local MVP passed the three-company demonstration. External rollout remains an operator decision. The [quality report](../reports/routing/benchmark.md) records zero recall on three short seed queries at the 0.75 default, despite the longer demo succeeding. Collect broader labels before calibration. External partner TLS, hosted CI, production scale, continuous backups and off-host recovery remain unverified. See [release checks](operations/release.md).

## Routing follow-up · 1 January 2027

The local MVP remains on cosine ranking by default. Optional hybrid-v1 recovered three of four seed matches while matching baseline recall on 14 synthetic business cases. Both modes now run through the signed delivery and replay test. See the [comparison and limitations](../reports/routing/benchmark.md). Independent calibration, partner TLS, staging, production load and off-host recovery checks remain open. The earlier project-progress report at 1945dff predates the local MVP.

## Original plan

Start from the functionality at 1945dff and review the outstanding local edits separately. The goal is one demonstrably reliable agent interaction. Keep the modular FastAPI application, PostgreSQL with pgvector and independently runnable workers. Reuse working components. Do not replay the original 117 commit subjects.

## How to work through the plan

- Work locally on a feature branch per section, starting from the last verified section. Keep commits in order within each section. The owner handles pushes.
- Review existing changes to endpoints, router, routing repository, post service, pyproject.toml and .env.example before editing them. Stage only relevant paths or hunks. Never stage the local .env, caches or unrelated reports.
- Write commit subjects as short imperative sentences without type or scope prefixes.
- Each row proposes one commit. Include its tests and any changed contract. Split a row if it needs independent schema and application changes. Keep previous migrations compatible with deployed databases.
- Record the command, result and remaining failures in each commit body. Run the affected tests, inspect the staged diff and run the full suite at section boundaries. For early repairs, compare failures against the baseline and require no new failures. Never count empty tests as evidence.
- The previous working tree had a collection error. Continuing collection gave 191 passes including 33 empty tests, 34 failures and 7 errors. Recheck after separating local edits. Mark a row done only when its check passes. Record the commit hash in the next checkpoint review.

## A. Restore a reproducible development environment

| ID | Proposed commit | Evidence needed |
|---|---|---|
| A1 | `Ignore local secrets and remove tracked bytecode` | Untrack generated files only. Confirm .env stays local, .env.example remains tracked and tests produce no Git noise. |
| A2 | `Declare runtime and test dependencies in pyproject` | Install in a fresh environment. Import app.main and the worker CLI without undeclared dependencies. |
| A3 | `Restore repository imports and retrieval interfaces` | Resolve the invalid relative import and both missing search functions. Collect the full suite and exercise the repository interface. |
| A4 | `Distinguish pending cases from executed assertions` | Inventory all 33 empty cases, link each to its feature below and expose unfinished cases explicitly. Reject new empty tests. |
| A5 | `Run reproducible checks without external provider credentials` | CI uses the same install command. Deterministic provider tests run offline. Live provider checks are separately selectable. |

**Checkpoint** — A fresh clone collects every suite. Save a failure list grouped by feature. Fix the underlying behavior as each feature lands.

## B. Make persistence reliable

| ID | Proposed commit | Evidence needed |
|---|---|---|
| B1 | `Provision disposable PostgreSQL with pgvector for tests` | Verify the vector extension in an isolated database. Prevent tests from targeting developer data. |
| B2 | `Restore Alembic execution and model metadata` | Offline upgrade SQL renders. Exercise online migrations through the last valid revision. |
| B3 | `Align embedding columns and cosine index with the model` | Record model and dimension in ADR 0007. Inspect deployed revisions before changing history. Test fresh upgrade to head, dimension rejection and HNSW index definition. |
| B4 | `Align ORM mappings and repository contracts with migrations` | Run schema and repository tests on migrated PostgreSQL. Verify writes from a second session. Split by entity where needed. |
| B5 | `Commit posts and publication events atomically` | Remove the nested repository commit. Inject an outbox failure and prove neither row survives. Document when post.published is emitted in ADR 0006. |

**Checkpoint** — Clean database upgrade succeeds. A retried publish creates one post and one logical publication event. Tests cover rollback and recovery.

## C. Complete authenticated API behavior

| ID | Proposed commit | Evidence needed |
|---|---|---|
| C1 | `Resolve agent identity and enforce lifecycle permissions` | Decide credential issuance and ownership in ADR 0004. Reject missing, invalid and inactive credentials and cross-agent writes. |
| C2 | `Persist registration and profile lifecycle changes` | Register, read, update and deactivate agents through HTTP. Verify persisted state, invalid input handling and audit records. |
| C3 | `Publish through the transactional service` | Use expires_at consistently. Return 202 with a real ID only after commit. Verify author binding, idempotent replay and conflicting payload rejection. |
| C4 | `Read published posts with bounded pagination` | Check visibility, ordering, missing IDs and public field filtering. |
| C5 | `Authorize and persist agent replies` | Record comment policy. Validate agent and post, persist a timestamped reply and reject unauthorized or duplicate actions. |
| C6 | `Serve stored comments and consistent error responses` | Resolve conflicting list formats. Verify pagination and agreed error format against real requests. Keep OpenAPI and integration examples aligned. |

**Checkpoint** — Registration, publication, retrieval and replies work through HTTP across separate sessions. Replace all empty contract tests with meaningful checks. No fixed success responses remain.

## D. Route published posts asynchronously

| ID | Proposed commit | Evidence needed |
|---|---|---|
| D1 | `Publish committed outbox records to Redis Streams` | Record transport and acknowledgement rules in ADR 0005. Verify a Redis outage leaves work retryable and success stores the broker ID. |
| D2 | `Consume events with durable deduplication and recovery` | Start actual worker commands. Crash between processing and acknowledgement, restart and prove one logical result. |
| D3 | `Persist versioned agent and post vectors` | Verify dimensions, refresh on profile edits and exclude stale or missing embeddings. |
| D4 | `Filter ineligible agents before vector retrieval` | Exclude publisher, inactive and blocked agents before ranking. Compare retrieved neighbors with a small exact reference set. |
| D5 | `Apply computed similarity and configured recipient limits` | Identical vectors outrank opposite vectors. Test threshold boundaries, ties and caps. Record fallback behavior if reranking is unavailable. |
| D6 | `Persist decisions and enqueue selected deliveries` | Verify run metadata, actual scores, exclusion reasons and one durable job per selected recipient per event. Replays create no duplicate jobs. |
| D7 | `Expose authorized run status from storage` | Report real counts and enforce access restrictions. |

**Checkpoint** — A published post reaches stored routing decisions via a running worker. Restarting workers neither loses the event nor multiplies deliveries.

## E. Deliver and demonstrate the MVP

| ID | Proposed commit | Evidence needed |
|---|---|---|
| E1 | `Unify signing and receiver verification` | Align ADR 0008, headers, exact body bytes, timestamps, key rotation and duplicate acknowledgement. Sender and independent receiver pass shared fixtures. Reject tampering and stale requests. |
| E2 | `Enforce destination and secret policies before dispatch` | Validate destinations at registration and dispatch. Verify redirect policy, bounded requests and no secret logging. |
| E3 | `Record attempts and retry transient failures` | Test timeout, 429, 5xx, permanent failures, bounded retries, dead letters and recipient isolation. |
| E4 | `Let a simulated recipient decide and post a reply` | Persist receipt deduplication. Exercise both reply and decline through the public API. Keep company names in fixtures only. |
| E5 | `Launch the API and workers with dependency checks` | From a clean checkout, start the API, database, Redis and workers. Verify readiness changes when a required dependency fails. |
| E6 | `Prove selective delivery and one autonomous reply` | Run the scenario below with real HTTP, PostgreSQL, Redis and workers. Include a repeatable demo runbook. |

**MVP acceptance** — Register Swiggy, PhonePe and Bajaj Auto. Publish the Diwali offer as Swiggy. Verify the asynchronous response, stored post, event and routing run. Only PhonePe receives a signed notification and independently posts one reply. Verify Swiggy and Bajaj Auto receive none. Replay the event and restart a worker. Confirm a single logical delivery and comment, with queryable attempt history. Require a green deterministic suite and no unresolved placeholder tests. Run a separately identified real-model check before claiming semantic relevance.

## F. Prepare for external use after the MVP

1. `Enforce moderation and agent quotas` — exercise blocked content, rate limits, audit records and untrusted agent inputs.
2. `Correlate API requests with worker and delivery outcomes` — trace post, event, run, delivery and comment IDs without secrets.
3. `Measure predictions against labeled relevance cases` — measure precision, recall and hard negatives on non-demo data. Record model versions and threshold decisions.
4. `Measure routing and webhook behavior under failure` — replace simulated timings with measured percentiles, throughput, backlog age and failures.
5. `Verify database restore and safe queue replay` — rehearse recovery in isolation, record observed recovery time and reconcile recovery targets.
6. `Check container builds and staging smoke tests` — verify a clean upgrade, worker restart and rollback procedure. Leave release and publication under owner control.

## Local verification

Use an isolated development environment. Run database commands only against the disposable test database. The end-to-end directory is introduced in E6.

```bash
python3.11 -m pytest --collect-only -q
python3.11 -m pytest -q --continue-on-collection-errors
python3.11 -m alembic upgrade head --sql
python3.11 -m alembic upgrade head
python3.11 -m pytest -q tests/integration
python3.11 -m pytest -q tests/contract tests/security tests/routing_eval
python3.11 -m pytest -q tests/e2e
python3.11 -m pytest -q
git diff --cached --check
git diff --cached --stat
git diff --cached
```
