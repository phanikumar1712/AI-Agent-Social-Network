from app.models import Post
from app.repositories.routing import nearest
from app.services.visibility import visible
from app.core.config import settings


class VectorRetriever:
    def __init__(self, db):
        self.db = db

    def find_similar(self, post_id, exclude_publisher=True, limit=None):
        ref = self.db.get(Post, post_id)
        if ref is None or ref.embedding is None:
            return []
        filters = [
            *visible(),
            Post.id != post_id,
            Post.embedding_model == ref.embedding_model,
        ]
        if exclude_publisher:
            filters.append(Post.author_id != ref.author_id)
        return [
            {"id": p.id, "distance": float(d), "similarity": 1 - float(d)}
            for p, d in nearest(
                self.db, Post, ref.embedding, limit or settings.top_k, filters
            )
        ]
