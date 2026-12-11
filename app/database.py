from pydantic_settings import BaseSettings
from sqlalchemy import create_engine, sessionmaker, declarative_base

class Settings(BaseSettings):
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    
    @property
    def database_url(self) -> str:
        return f"postgres://{self.DB_USER}:{self.DB_PASSWORD}@localhost:5432/{self.DB_NAME}"

    class Config:
        env_file = ".env"
        
settings = Settings()
engine = create_engine(settings.database_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()