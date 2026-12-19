#app/db.py

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

settings = get_settings()

# echo=False: don't print SQL statements to the terminal
# pool_pre_ping=True: check a pooled connection is alive before using it
#   (Supabase closes idle connections)
engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
    pool_size=5,       # the Supabase free tier allows few connections
    max_overflow=5,
)

# expire_on_commit=False: attributes stay readable after commit,
# which async code needs (no lazy reloads allowed).
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session