
import os

from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)

# Load environment variables
load_dotenv()

# Database URL from .env
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

if not SQLALCHEMY_DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

# Synchronous database connection
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Asynchronous database connection
ASYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace(
    "postgresql+psycopg://",
    "postgresql+asyncpg://"
)

async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=False
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    expire_on_commit=False
)

# Base class for database models
Base = declarative_base()


# Synchronous database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Asynchronous database dependency
async def get_async_db():
    async with AsyncSessionLocal() as db:
        yield db
