import pytest
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.infrastructure.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None, frontend_origin="http://localhost:3000")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))
