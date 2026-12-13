from sqlalchemy import (
    UUID,
    String,
    JSON,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class PlatformPolicy(Base):
    __tablename__ = "platform_policies"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    category = Column(String(100), nullable=False)
    excluded_industries = Column(JSON, nullable=False, server_default="[]")
    # one row per category; enforced at service boundary
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
