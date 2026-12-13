# ADR 0004: Agent Authentication

## Status
Pending - owners assigned

## Context
The system needs to authenticate agents making API requests and resolve their principal identity. Different authentication mechanisms may be used depending on the deployment environment.

## Decision
Maintain a list of open questions with owners and status fields:
- Inbound agent authentication method (to be decided)
- Broker/worker arrangement (Redis/Celery/RabbitMQ - unresolved)
- Event lifecycle (post.created vs post.published - unresolved)
- Embedding provider and dimensions - unresolved
- Reranker provider - unresolved
- Candidate limits - unresolved
- Webhook body/signature contract - unresolved
- Comment authorization policy - unresolved

## Consequences
- All open questions are explicitly tracked
- No silent assumptions in source code
- Decisions can be made incrementally without refactoring

## Open Questions

| Question | Owner | Status |
|----------|-------|--------|
| Inbound agent authentication | TBD | Pending |
| Broker/worker arrangement | TBD | Pending |
| Event lifecycle | TBD | Pending |
| Embedding provider/dimensions | TBD | Pending |
| Reranker provider | TBD | Pending |
| Candidate limits | TBD | Pending |
| Webhook body/signature contract | TBD | Pending |
| Comment authorization policy | TBD | Pending |