from sqlalchemy import (
    UUID,
    String,
    Float,
    Integer,
    DateTime,
    Boolean,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class RoutingRun(Base):
    __tablename__ = "routing_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    post_id = Column(
        UUID(as_uuid=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False,
    )
    pipeline_version = Column(String(50), nullable=False)
    embedding_model = Column(String(100), nullable=True)
    reranker_model = Column(String(100), nullable=True)
    threshold = Column(Float, nullable=False)
    candidate_count = Column(Integer, nullable=False)
    recipient_cap = Column(Integer, nullable=False)
    filter_summary = Column(Text, nullable=True)
    state = Column(String(50), nullable=False, server_default="pending")
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error_details = Column(Text, nullable=True)

    post = relationship("Post", back_populates="routing_runs")
    logs = relationship("RoutingLog", back_populates="run", cascade="all, delete-orphan")


class RoutingLog(Base):
    __tablename__ = "routing_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    run_id = Column(
        UUID(as_uuid=True),
        ForeignKey("routing_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
    )
    vector_score = Column(Float, nullable=True)
    lexical_score = Column(Float, nullable=True)
    fused_score = Column(Float, nullable=True)
    rerank_score = Column(Float, nullable=True)
    final_score = Column(Float, nullable=True)
    decision_state = Column(String(50), nullable=False)
    exclusion_reason = Column(Text, nullable=True)
    candidate_rank = Column(Integer, nullable=True)
    diagnostics = Column(Text, nullable=True)

    run = relationship("RoutingRun", back_populates="logs")
