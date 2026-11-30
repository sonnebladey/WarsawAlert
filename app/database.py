from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker 
from app.config import settings 

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine) #bind craeted sessions with Engine

def get_db():
    with SessionLocal() as session: 
        yield session 