import shutil
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db import base_all_models  # noqa: F401  registers models
from app.db.base import Base
from app.db.session import get_db
from app.main import app

# In-memory SQLite for fast, isolated tests — Postgres-only features (pgvector, etc.)
# are not exercised in Phase 1 tests since they don't touch those tables yet.
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # Redirect file uploads to a throwaway temp dir so tests never touch the
    # real backend/uploads/ folder and always clean up after themselves.
    original_upload_dir = settings.UPLOAD_DIR
    temp_dir = tempfile.mkdtemp(prefix="legalcase_test_uploads_")
    settings.UPLOAD_DIR = temp_dir

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    settings.UPLOAD_DIR = original_upload_dir
    shutil.rmtree(temp_dir, ignore_errors=True)
