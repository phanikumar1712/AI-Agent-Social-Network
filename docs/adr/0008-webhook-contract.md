# ADR 0008: Webhook Contract

## Status
Pending - owners assigned

## Context
The system needs to define the webhook body format and signature contract for secure delivery.

## Decision
Maintain as open question with owner and status:
- Webhook body schema (to be defined)
- Signature method (HMAC-SHA256 - presumed but unrecorded)
- Timestamp window (to be defined)
- Key rotation policy (to be defined)

## Consequences
- Webhook security depends on proper signature verification
- Clear contract enables interoperability

## Open Questions

| Question | Owner | Status |
|----------|-------|--------|
| Webhook body schema | TBD | Pending |
| Timestamp window | TBD | Pending |
| Key rotation policy | TBD | Pending |