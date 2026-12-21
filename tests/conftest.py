import pytest

from app.auth import get_claims
from app.main import app

FULL_ACCESS = {"appid": "test-app", "roles": ["Tasks.Read", "Tasks.Write"]}

@pytest.fixture(autouse=True)
def fake_auth():
    app.dependency_overrides[get_claims] = lambda: FULL_ACCESS   # pretend a valid token arrived
    yield
    app.dependency_overrides.clear()                         # undo after each test