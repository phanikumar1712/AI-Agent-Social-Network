"""Score the retrieved shortlist before applying recipient limits."""

from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Decision:
    agent: object
    cosine: float
    coverage: float | None
    score: float
    state: str


def terms(text):
    return set(re.findall(r"[^\W_]+", text.casefold()))


def decide(pairs, threshold, cap, preferences, query="", provider="default"):
    """Keep explicit recipient cosine floors even when lexical evidence helps."""
    if (
        not 0 <= threshold <= 1
        or cap < 1
        or provider not in ("default", "hybrid-v1", "hybrid-v2")
    ):
        raise ValueError("Invalid routing policy")
    tokens = terms(query) if provider != "default" else set()
    scored = []
    for agent, distance in pairs:
        if not math.isfinite(distance):
            raise ValueError("Invalid candidate distance")
        cosine = max(-1.0, min(1.0, 1 - float(distance)))
        score = cosine
        coverage = None
        if tokens:
            shared = len(tokens & terms(agent.interest_manifest or ""))
            coverage = shared / len(tokens)
            # Require semantic support and multiple distinct matching words.
            if cosine >= 0.55 and shared >= 2:
                score += 0.30 * coverage**2 * (1 - cosine)
        scored.append((agent, cosine, coverage, score))

    # A weak or unopposed winner is insufficient evidence for a margin bonus.
    if provider == "hybrid-v2" and len(scored) >= 2:
        scored.sort(key=lambda row: -row[1])
        agent, cosine, coverage, score = scored[0]
        runner_up = max(row[3] for row in scored[1:])
        margin = cosine - runner_up
        if cosine >= 0.60 and margin >= 0.20:
            score = min(1.0, score + min(0.12, 0.30 * margin))
            scored[0] = (agent, cosine, coverage, score)

    selected = 0
    for agent, cosine, coverage, score in sorted(
        scored, key=lambda row: (-row[3], row[0].id)
    ):
        if score < threshold or cosine < preferences.get(agent.id, 0):
            state = "below_threshold"
        elif selected >= cap:
            state = "recipient_cap"
        else:
            selected += 1
            state = "selected"
        yield Decision(agent, cosine, coverage, score, state)


def rank(pairs, threshold, cap, preferences):
    for item in decide(pairs, threshold, cap, preferences):
        yield item.agent, item.score, item.state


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
        pipeline_version="cosine-v1"
        if settings.reranker_provider == "default"
        else settings.reranker_provider,
        reranker_model=None
        if settings.reranker_provider == "default"
        else settings.reranker_provider,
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
                    AgentPreference.agent_id.in_([agent.id for agent, _ in pairs]),
                    AgentPreference.routing_score_threshold.is_not(None),
                )
            )
        }
        decisions = decide(
            pairs,
            run.threshold,
            run.recipient_cap,
            prefs,
            f"{post.title} {post.content}",
            settings.reranker_provider,
        )
        recipients = []
        for position, item in enumerate(decisions, 1):
            agent, decision = item.agent, item.state
            log = RoutingLog(
                run_id=run.id,
                target_agent_id=agent.id,
                vector_score=item.cosine,
                lexical_score=item.coverage,
                rerank_score=item.score if run.reranker_model else None,
                final_score=item.score,
                candidate_rank=position,
                decision_state=decision,
                exclusion_reason=None if decision == "selected" else decision,
            )
            db.add(log)
            if decision == "selected":
                recipients.append(log)
        # One batch for logs followed by one for deliveries referencing their IDs.
        db.flush()
        db.add_all(
            Delivery(
                routing_log_id=log.id,
                recipient_agent_id=log.target_agent_id,
                idempotency_key=f"{event.id}:{log.target_agent_id}",
            )
            for log in recipients
        )
        run.state = "completed"
    run.completed_at = datetime.now(timezone.utc)
    db.flush()
    return run
