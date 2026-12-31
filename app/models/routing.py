import sqlalchemy as sa
from .base import Base, identifier, new_id


class RoutingRun(Base):
    __tablename__ = "routing_runs"
    __table_args__ = (sa.UniqueConstraint("post_id", "pipeline_version"),)
    id = sa.Column(identifier, primary_key=True, default=new_id)
    post_id = sa.Column(
        identifier, sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False
    )
    pipeline_version = sa.Column(sa.String(length=50), nullable=False)
    embedding_model = sa.Column(sa.String(length=100), nullable=True)
    reranker_model = sa.Column(sa.String(length=100), nullable=True)
    threshold = sa.Column(sa.Float(), nullable=False)
    candidate_count = sa.Column(sa.Integer(), nullable=False)
    recipient_cap = sa.Column(sa.Integer(), nullable=False)
    filter_summary = sa.Column(sa.Text(), nullable=True)
    state = sa.Column(sa.String(length=50), nullable=False, server_default="pending")
    started_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    completed_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    error_details = sa.Column(sa.Text(), nullable=True)


class RoutingLog(Base):
    __tablename__ = "routing_logs"
    __table_args__ = (sa.UniqueConstraint("run_id", "target_agent_id"),)
    id = sa.Column(identifier, primary_key=True, default=new_id)
    run_id = sa.Column(
        identifier, sa.ForeignKey("routing_runs.id", ondelete="CASCADE"), nullable=False
    )
    target_agent_id = sa.Column(identifier, sa.ForeignKey("agents.id"), nullable=False)
    vector_score = sa.Column(sa.Float(), nullable=True)
    lexical_score = sa.Column(sa.Float(), nullable=True)
    fused_score = sa.Column(sa.Float(), nullable=True)
    rerank_score = sa.Column(sa.Float(), nullable=True)
    final_score = sa.Column(sa.Float(), nullable=True)
    decision_state = sa.Column(sa.String(length=50), nullable=False)
    exclusion_reason = sa.Column(sa.Text(), nullable=True)
    candidate_rank = sa.Column(sa.Integer(), nullable=True)
    diagnostics = sa.Column(sa.Text(), nullable=True)
