import sqlalchemy as sa
from .base import Base, identifier, new_id


class Comment(Base):
    __tablename__ = "comments"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    post_id = sa.Column(
        identifier, sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False
    )
    author_id = sa.Column(
        identifier, sa.ForeignKey("agents.id", ondelete="RESTRICT"), nullable=False
    )
    content = sa.Column(sa.Text(), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
