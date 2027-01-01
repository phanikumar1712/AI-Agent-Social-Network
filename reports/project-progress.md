> **Historical review of 1945dff.** This review and its CSV audit predate the MVP changes. See the [current implementation record](../docs/MVP_COMPLETION_PLAN.md) for verified progress.

# AI Agent Social Network progress review

31 December 2026 · local main at 1945dff with existing uncommitted edits · Python 3.11

**Milestone 1 is still open.** There is useful implementation work across all ten phases, including schemas, repositories, routing helpers, signing utilities, a receiver harness and worker modules. The primary API cannot complete the first business transaction. None of the five milestones in IMPLEMENTATION_ROADMAP.md §18 has enough evidence for sign-off. Keep the system internal until the workflow and authorization checks pass.

## Evidence and limits

The review covered the 27 Markdown files present before this report, including ignored planning documents, two local performance reports, three empty READMEs and pytest's generated cache notice. I used the PRD §9 and §18, system design §21, database checklist, roadmap exit criteria and commit plan as the acceptance baseline. The results describe the working tree. An earlier commit claiming all 117 steps were implemented cannot establish their acceptance today.

[Commit plan audit](commit-plan-audit.csv) maps all 117 items to objectives, validation criteria, Git subjects and paths. All listed paths exist for 85 items, some for 25 and none for 7. These are literal path checks. Renamed files and provider placeholders may miss real work, and empty files count as present. No completion percentage follows from these counts.

### Local checks

- FastAPI imports and OpenAPI lists two health routes and six application routes. Readiness always returns ready.
- A TestClient request with an empty post body returned 422. A valid title and content raised AttributeError at app/api/v1/endpoints/posts.py line 26. The handler reads expiry, while the schema declares expires_at. The success response also hardcodes post-1 and never invokes persistence.
- A direct call to RoutingPipeline._score_candidates with query [1, 0] and candidates [1, 0] and [-1, 0] assigned both 0.5. Lines 52–53 calculate cosine similarity and discard it.
- Alembic lists one head at 0015. Offline SQL generation fails importing engine_from_metadata in migrations/env.py line 2. That file also leaves metadata unset and never calls its migration functions. No live PostgreSQL migrations, Redis delivery, external partner demo or production load test were performed.
- Default pytest collection stops at app/models/routing.py line 1 due to an invalid relative import. The repository module also lacks the two search functions imported by test_vector_retrieval.py. Continuing after collection errors produced these results.

| Suite | Passed | Of which empty | Failed | Errors |
|---|---:|---:|---:|---:|
| Unit | 84 | 0 | 0 | 0 |
| Contract | 36 | 28 | 6 | 0 |
| Integration | 44 | 2 | 28 | 7 |
| Routing evaluation | 6 | 3 | 0 | 0 |
| Security | 21 | 0 | 0 | 0 |
| Total | 191 | 33 | 34 | 7 |

Errors include one collection error and six fixture errors. Empty counts match passing test functions containing only pass or constant expressions such as docstrings. All five post creation contract tests are empty. Remaining passes vary in strength. The shared SQLite fixture creates a subset of tables from ORM metadata. Missing-table failures there do not establish the state of PostgreSQL. Other failures include mismatched repository arguments, response contracts and provider DNS errors.

## Roadmap and all 18 P0 requirements

| Phase | Evidence and remaining work |
|---|---|
| 0 · Decisions | ADRs 0001–0003 accept a modular monolith, PostgreSQL with pgvector and external agent autonomy. ADRs 0004–0008 still list TBD owners or pending choices for identity, transport, publication, providers and webhook behavior. |
| 1 · Foundation | 15 revisions exist. Fix the Alembic environment, use vector columns in 0002 and 0003 instead of scalar floats, and specify USING hnsw in 0015. Confirm the model dimension before migration. The database checklist assumes 1,536 while app/core/config.py defaults to 384. |
| 2 · Agents AG-01–04 | Registration schemas and service code exist. Only deactivation is mounted for agents and it returns a fixed acknowledgement. Registration, invalid-input handling, embedding persistence and inactive-agent exclusion need a connected API test. |
| 2 · Posts PO-01–04 | Required fields have validation. Valid publication crashes. The principal dependency returns None. Post reads are absent and publisher exclusion is missing in the pipeline eligibility check. |
| 2 · Comments CO-01–03 | The list route always returns an empty page. No comment creation route verifies the author, checks the target post and persists the comment with a timestamp. |
| 3 · Embeddings | Provider interfaces, dimension checks and retrieval code exist. Resolve provider configuration, fix retrieval imports and demonstrate actual indexed nearest-neighbor results against PostgreSQL. |
| 4 · Events | app/repositories/posts.py line 26 commits before app/services/post_service.py adds the outbox event. A failure between writes can strand a post. Define when post.created becomes post.published. Publisher success and rescheduling are empty methods, and worker commands only print messages. |
| 5 · Routing RT-01–04 | Eligibility, scoring and threshold helpers exist. The pipeline passes post context as blocked industries, drops similarity scores and creates in-memory delivery dictionaries. RoutingRepository does not persist decisions. The status endpoint always reports three selected. Verify the configured threshold, recipient cap and audit history on stored candidates. |
| 6 · Webhooks WH-01–03 | Signing and receiver tests exist. The dispatcher passes an extra key argument to sign and expects a different result key. The API receiver never compares a supplied signature. Prove durable jobs, signed delivery, retry history and deduplication together. |
| 7 · Autonomous response | Fixtures and a publisher helper exist. The receiver acknowledges without storing a deduplication record. The planned decision agent, comment flow and tests/e2e directory are absent. |
| 8 · Safety and evaluation | Some isolated checks pass. The routing evaluator counts nonempty positive labels as recall without running retrieval. Measure actual predictions against labels. Connect authentication, authorization, moderation and dependency checks to live handlers. |
| 9 · Operations | Dockerfile, CI and README require a missing requirements.txt. Compose runs python -m app.factory, which defines a factory and exits. No worker services are defined. The performance reports contain placeholders and the routing script fabricates constant latencies. Capacity remains unknown. |

## Documentation to reconcile

- README.md mixes Freebuff branding with the social network. Align installation, migration and startup instructions with a clean environment. Use the vector extension name from migration 0001 in README and the backup guide.
- API_SPECIFICATION.md covers only webhooks. Neither documented route matches OpenAPI. The spec gives 409 for duplicate deliveries while the integration guide also prescribes 2xx. The guide describes Base64 signing and the helper uses hexadecimal output over timestamp and decoded payload. Agree on a single byte format, timestamp policy, headers and duplicate response, then test sender and receiver together.
- The three operations guides need a restore drill. Reconcile the 24-hour recovery point, two-hour log backup interval and one-hour loss tolerance. Check queue SQL against actual tables and replace the disaster recovery startup command.
- reports/routing/README.md promises versioned evaluation results. The evaluation script defines main without invoking it. Record measured results and model versions before selecting a release threshold.
- CONTRIBUTING.md calls for small tested changes. The six top-level planning/specification files are ignored by Git. The local .env is untracked and .gitignore does not exclude it. Keep credentials out of commits, decide which plans should be shared and remove the 160 tracked bytecode files in a separate cleanup.

## Recommended sequence

1. Restore reliable checks. Fix collection, replace empty contract tests with real requests and use a reproducible dependency set in CI and Docker. Separate provider-dependent tests from deterministic tests.
2. Run migrations on fresh PostgreSQL with pgvector. Test schema, dimensions and index usage. Use one transaction for post and outbox and prove both roll back on an injected failure.
3. Finish authenticated registration, post create/read and comment create/list. Prove records survive a new database session and that inactive or unauthorized agents cannot write.
4. Run the publisher and workers against Redis. Test duplicate events, publisher exclusion, known vector rankings, threshold decisions and persisted delivery attempts.
5. Use the roadmap §17.7 demo as the MVP gate. Swiggy publishes, PhonePe alone receives a signed notification and independently comments once. Bajaj Auto and Swiggy receive nothing. Replay the event and verify no duplicate action. Then benchmark and rehearse recovery.

### Reproduce the diagnostic checks

```bash
python3.11 -B -m pytest -p no:cacheprovider -q
python3.11 -B -m pytest -p no:cacheprovider -q --continue-on-collection-errors
python3.11 -B -m alembic heads
python3.11 -B -m alembic upgrade head --sql
python3.11 -B -c 'from app.main import app; print(list(app.openapi()["paths"]))'
```
