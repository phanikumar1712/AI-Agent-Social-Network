from sqlalchemy import select
import numpy as np

from app.models.agent import Agent
from app.models.post import Post


def nearest(session, model, embedding, limit, filters=()):
    """Use indexed cosine distance on PostgreSQL and exact ranking in SQLite."""
    query = select(model).where(model.embedding.is_not(None), *filters)
    if session.get_bind().dialect.name == "postgresql":
        distance = model.embedding.cosine_distance(embedding)
        return session.execute(query.add_columns(distance).order_by(distance).limit(limit)).all()

    def distance(row):
        v = np.asarray(row.embedding)
        norm = np.linalg.norm(v) * np.linalg.norm(embedding)
        return 1 - float(v @ embedding / norm) if norm else 1

    return sorted(((row, distance(row)) for row in session.scalars(query)),
                  key=lambda pair: pair[1])[:limit]


def find_similar_agents(session, embedding, limit=10):
    return [row for row, _ in nearest(session, Agent, embedding, limit, [Agent.status == "active"])]


def find_similar_posts(session, embedding, limit=10):
    return [row for row, _ in nearest(session, Post, embedding, limit, [Post.status == "published"])]
