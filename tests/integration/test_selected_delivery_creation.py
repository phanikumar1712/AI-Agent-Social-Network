from app.models import Post, Delivery
from app.routing.pipeline import route


def test_visibility_rechecked_before_routing(db, published, enroll):
    enroll("other")
    db.get(Post, published).status = "archived"
    assert route(db, published).state == "skipped"
    assert not db.query(Delivery).count()
