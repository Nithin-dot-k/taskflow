import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from database import engine, get_db
from main import app

# Fixture 1: Starts a transaction and rolls it back after each test
@pytest.fixture()
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=connection)
    session = TestingSessionLocal()

    yield session

    session.close()
    transaction.rollback()
    connection.close()

# Fixture 2: Provides a TestClient using that rollback session
@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()