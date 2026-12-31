"""Cosine ranking for stored post and agent vectors."""


def rank(pairs, threshold, cap, preferences):
    """Return auditable decisions with stable ties and recipient-specific floors."""
    if not 0 <= threshold <= 1 or cap < 1:
        raise ValueError("Invalid routing policy")
    selected = 0
    for agent, distance in sorted(pairs, key=lambda pair: (pair[1], pair[0].id)):
        score = max(-1.0, min(1.0, 1 - float(distance)))
        floor = max(threshold, preferences.get(agent.id, 0))
        if score < floor:
            decision = "below_threshold"
        elif selected >= cap:
            decision = "recipient_cap"
        else:
            selected += 1
            decision = "selected"
        yield agent, score, decision


def route(db, event_id):
    from sqlalchemy import select
    from datetime import datetime, timezone
    from app.models import (
        Post,
        OutboxEvent,
        RoutingRun,
        RoutingLog,
        Delivery,
        AgentPreference,
    )
    from app.core.config import settings
    from app.repositories.routing import candidates
    from app.services.visibility import visible

    event = db.get(OutboxEvent, event_id, with_for_update=True)
    if not event or event.event_type != "post.published":
        raise ValueError("Unknown publication event")
    run = db.get(RoutingRun, event_id)
    if run:
        return run
    post = db.scalar(select(Post).where(Post.id == event.aggregate_id, *visible()))
    run = RoutingRun(
        id=event_id,
        post_id=event.aggregate_id,
        pipeline_version="cosine-v1",
        threshold=settings.score_threshold,
        recipient_cap=settings.max_recipients,
        state="skipped",
        candidate_count=0,
    )
    db.add(run)
    db.flush()
    if post:
        run.embedding_model = post.embedding_model
        pairs = candidates(db, post, settings.top_k)
        run.candidate_count = len(pairs)
        prefs = {
            p.agent_id: p.routing_score_threshold / 100
            for p in db.scalars(
                select(AgentPreference).where(
                    AgentPreference.routing_score_threshold.is_not(None)
                )
            )
        }
        for position, (agent, score, decision) in enumerate(
            rank(pairs, run.threshold, run.recipient_cap, prefs), 1
        ):
            log = RoutingLog(
                run_id=run.id,
                target_agent_id=agent.id,
                vector_score=score,
                final_score=score,
                candidate_rank=position,
                decision_state=decision,
                exclusion_reason=None if decision == "selected" else decision,
            )
            db.add(log)
            db.flush()
            if decision == "selected":
                db.add(
                    Delivery(
                        routing_log_id=log.id,
                        recipient_agent_id=agent.id,
                        idempotency_key=f"{event.id}:{agent.id}",
                    )
                )
        run.state = "completed"
    run.completed_at = datetime.now(timezone.utc)
    db.flush()
    return run
