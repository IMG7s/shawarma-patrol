from pytest import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import DATABASE_URL

try:
    assert (
        DATABASE_URL is not None
    ), "DATABASE_URL is not set in the environment variables."
except AssertionError as e:
    print(e)
    exit()

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
