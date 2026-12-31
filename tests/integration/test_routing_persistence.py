from app.models import Agent, Post, RoutingRun, RoutingLog, Delivery
from app.routing.pipeline import route


def test_persist_and_replay(db, published, enroll):
    yes, _ = enroll("yes")
    no, _ = enroll("no")
    v = db.get(Post, published).embedding
    db.get(Agent, yes["agent_id"]).embedding = v
    db.get(Agent, no["agent_id"]).embedding = [-x for x in v]
    run = route(db, published)
    db.commit()
    assert route(db, published).id == run.id
    assert db.query(RoutingRun).one().candidate_count == 2
    logs = db.query(RoutingLog).order_by(RoutingLog.candidate_rank).all()
    assert [log.decision_state for log in logs] == ["selected", "below_threshold"]
    assert db.query(Delivery).one().recipient_agent_id == yes["agent_id"]
