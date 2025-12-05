from app.db.database import engine
from app.db.models import Base

def init_db():
    print("Creating tables in MySQL...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")
