# ADR 0005: Event Transport

## Status
Pending - owners assigned

## Context
The system needs to decide on the event transport mechanism for internal communication between components (e.g., post.created vs post.published events).

## Decision
Maintain as open question with owner and status:
- Event transport mechanism (Redis/Celery/RabbitMQ - unresolved)
- Event lifecycle definitions (post.created vs post.published - unresolved)

## Consequences
- Transport mechanism decision will be made explicitly
- No implicit assumptions about event delivery

## Open Questions

| Question | Owner | Status |
|----------|-------|--------|
| Event transport mechanism | TBD | Pending |
| Event lifecycle definitions | TBD | Pending |