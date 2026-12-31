from uuid import uuid4
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()
identifier = sa.String(36).with_variant(UUID(as_uuid=False), "postgresql")
vector_type = Vector(384).with_variant(sa.JSON(none_as_null=True), "sqlite")


def new_id():
    return str(uuid4())
