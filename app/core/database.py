from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///./test.db"  # placeholder; override in production

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    """Yield a SQLAlchemy session for dependency injection."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
