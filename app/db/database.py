from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import MYSQL_URL

engine = create_engine(
    MYSQL_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
