# ADR 0006 – Publication

Accepted. The caller commits the post, idempotency record and post.published intent in one database transaction. Only approved posts are published. Held posts stay private without a routable event. The worker checks visibility again before routing. The event ID is the post ID for this single-publication MVP.
