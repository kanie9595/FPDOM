from sqlmodel import SQLModel, create_engine
from .settings import settings

engine = create_engine(settings.db_url, echo=False)

def init_db():
    SQLModel.metadata.create_all(engine)
