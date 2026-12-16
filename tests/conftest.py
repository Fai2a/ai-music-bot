import os
import sys

import pytest

# Project folder ko Python ke path mein daalo taake "import app" chal sake
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import auth  # noqa: E402
from app import create_app  # noqa: E402
from models import User, db  # noqa: E402


@pytest.fixture
def make_app(tmp_path):
    def _make(**overrides):
        config = {
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + str(tmp_path / "test.db"),
            "GENERATED_DIR": str(tmp_path / "generated"),
            "GOOGLE_CLIENT_ID": "",
            "GOOGLE_CLIENT_SECRET": "",
        }
        config.update(overrides)
        return create_app(config)
    return _make


@pytest.fixture
def app(make_app):
    return make_app()


@pytest.fixture(autouse=True)
def clear_login_attempts():
    auth._failed.clear()
    yield
    auth._failed.clear()


@pytest.fixture
def client(app):
    return app.test_client()


def make_user(app, email="ali@example.com", password="secret123", name="Ali"):
    with app.app_context():
        user = User(email=email, name=name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user.id


@pytest.fixture
def logged_in(app, client):
    make_user(app)
    r = client.post("/login", data={"email": "ali@example.com", "password": "secret123"})
    assert r.status_code == 302
    return client
