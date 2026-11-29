"""Test setup: database pms_test, rebuilt once per session through the real reset path (Alembic + seed L0).
Each test runs inside a transaction that is rolled back, so tests never see each other's changes."""
import os

if os.environ.get('PMS_DB') not in ('test', 'review'):   # never the demo database; the reviewer uses PMS_DB=review
    os.environ['PMS_DB'] = 'test'                         # must be set before app modules are imported

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.data.db import engine, get_db  # noqa: E402
from app.data.seed.reset import reset_demo  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope='session', autouse=True)
def _fresh_database():
    reset_demo()
    yield


@pytest.fixture
def db():
    conn = engine.connect()
    outer = conn.begin()
    session = Session(bind=conn, join_transaction_mode='create_savepoint', expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()
        outer.rollback()
        conn.close()


@pytest.fixture
def client(db):
    def _db():
        yield db
        db.flush()
    app.dependency_overrides[get_db] = _db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def login(client, username):
    from app.core.config import settings
    r = client.post('/api/auth/login', json={'username': username, 'password': settings.demo_password})
    assert r.status_code == 200, r.text
    return {'Authorization': f'Bearer {r.json()["token"]}'}
