
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from backend.models import Base, User


load_dotenv()

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")


@pytest.fixture(scope="session")
def test_engine():
    # Connect to the existing PostgreSQL database to create our test database.
    admin_url = URL.create(
        drivername="postgresql+psycopg",
        username=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        host="localhost",
        port=5432,
        database="postgres",
    )

    admin_engine = create_engine(
        admin_url,
        isolation_level="AUTOCOMMIT"
    )

    try:
        with admin_engine.connect() as connection:
            result = connection.execute(
                text(
                    "SELECT 1 FROM pg_database "
                    "WHERE datname = :database_name"
                ),
                {"database_name": "spotify_stats_test"}
            )

            if result.scalar() is None:
                connection.execute(
                    text("CREATE DATABASE spotify_stats_test")
                )
    finally:
        admin_engine.dispose()

    # Connect to our test database.
    test_url = URL.create(
        drivername="postgresql+psycopg",
        username=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        host="localhost",
        port=5432,
        database="spotify_stats_test",
    )

    engine = create_engine(test_url)

    yield engine

    engine.dispose()


@pytest.fixture(scope="session")
def create_test_tables(test_engine):
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session(test_engine, create_test_tables):
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    db = TestingSessionLocal()

    try:
        # Clear all tables before each database test.
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())

        db.commit()

        yield db

    finally:
        db.close()

@pytest.fixture
def user(db_session):
    user = User()
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user