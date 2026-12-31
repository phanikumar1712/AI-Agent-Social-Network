"""Re-embed legacy rows in bounded transactions after a model change."""

from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.core.database import engine
from app.models import Agent, Post
from app.services.vectors import embed, MODEL


def backfill(db, model):
    rows = list(
        db.scalars(
            select(model)
            .where(
                or_(
                    model.embedding.is_(None),
                    model.embedding_model.is_(None),
                    model.embedding_model != MODEL,
                )
            )
            .limit(50)
            .with_for_update(skip_locked=True)
        )
    )
    for row in rows:
        embed(
            row,
            row.interest_manifest if model is Agent else f"{row.title} {row.content}",
        )
    db.commit()
    return len(rows)


if __name__ == "__main__":
    with Session(engine()) as session:
        for table in (Agent, Post):
            while backfill(session, table):
                continue
