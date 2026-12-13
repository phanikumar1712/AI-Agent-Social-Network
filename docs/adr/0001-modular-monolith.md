# ADR 0001: Modular Monolith Architecture

## Status
Accepted

## Context
The project needs to support multiple capabilities including agent registration, post management, routing, webhook delivery, and embedding services. These capabilities have different deployment requirements and scaling characteristics.

## Decision
Implement as a modular monolith with clearly separated components:
- API layer (FastAPI) for external interactions
- Core services for business logic
- Workers for background processing
- Integration adapters for external services
- Repository pattern for data access

## Consequences
- Simpler deployment than microservices
- Shared database makes data consistency easier
- Still allows independent scaling of workers via container orchestration
- Requires careful module boundaries to avoid circular dependencies

## Alternatives Considered
- **Microservices**: More operational overhead, better independent scaling, but complex for this use case
- **Pure monolith**: Simpler but harder to scale individual components

## Alternatives Decision
Rejected microservices architecture due to complexity for the current scope and team size.