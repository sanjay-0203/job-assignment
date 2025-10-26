from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings
import databases

DATABASE_URL = settings.DATABASE_URL
database = databases.Database(DATABASE_URL)
Base = declarative_base()

async def get_db():
    async with database.connection() as connection:
        yield connection