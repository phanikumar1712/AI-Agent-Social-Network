# ADR 0002: Data and Vector Store

## Status
Accepted

## Context
The system needs to store agent profiles, posts, comments, and vector embeddings for semantic search and routing. Vector similarity search is critical for the routing pipeline.

## Decision
Use PostgreSQL as the system of record with pgvector extension for vector storage. pgvector provides:
- Native vector data type
- Indexing with HNSW for efficient similarity search
- Integration with existing SQL queries and ORM

## Consequences
- Single data store simplifies operations
- pgvector HNSW indexes provide efficient similarity search
- Existing SQL knowledge applies to vector queries
- Migration from non-vector databases requires pgvector extension setup

## Alternatives Considered
- ** dedicated vector database (Milvus, Pinecone)**: More features but adds operational complexity and another system to manage
- **Pure SQL similarity**: No external dependency but less efficient for high-dimensional vectors

## Alternatives Decision
Rejected dedicated vector database due to added operational complexity; pgvector within PostgreSQL provides sufficient functionality for the current scale.