from functools import lru_cache
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@lru_cache
def engine():
    return create_engine(
        os.environ["DATABASE_URL"], pool_pre_ping=True, hide_parameters=True
    )


def get_session():
    with Session(engine(), expire_on_commit=False) as db:
        yield db
