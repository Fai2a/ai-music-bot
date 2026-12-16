from unittest.mock import MagicMock

from models import User, db
from tests.conftest import make_user

SIGNUP = {"name": "Sara", "email": "Sara@Example.com", "password": "pass12345", "confirm": "pass12345"}


def test_signup_creates_user_with_hashed_password(app, client):
    r = client.post("/signup", data=SIGNUP)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/create")
    with app.app_context():
        user = User.query.filter_by(email="sara@example.com").first()
        assert user is not None
        assert user.password_hash != "pass12345"  # seedha password save nahi hona chahiye
        assert user.check_password("pass12345")
    assert client.get("/create").status_code == 200  # signup ke baad login ho gaya


def test_signup_duplicate_email_rejected(app, client):
    make_user(app, email="sara@example.com")
    r = client.post("/signup", data=SIGNUP)
    assert r.status_code == 200
    assert b"already exists" in r.data


def test_signup_short_password_and_mismatch(client):
    r = client.post("/signup", data={**SIGNUP, "password": "123", "confirm": "456"})
    assert b"at least 8 characters" in r.data
    assert b"do not match" in r.data


def test_login_and_logout(app, client):
    make_user(app)
    r = client.post("/login", data={"email": "ALI@example.com", "password": "secret123"})
    assert r.status_code == 302
    assert client.get("/create").status_code == 200

    r = client.post("/logout")
    assert r.status_code == 302
    assert client.get("/create").status_code == 302


def test_wrong_password(app, client):
    make_user(app)
    r = client.post("/login", data={"email": "ali@example.com", "password": "nope"})
    assert r.status_code == 200
    assert b"Incorrect email or password" in r.data
    assert client.get("/create").status_code == 302


def test_too_many_wrong_passwords_locks(app, client):
    make_user(app)
    for _ in range(5):
        client.post("/login", data={"email": "ali@example.com", "password": "nope"})
    # Ab sahi password bhi 15 minute tak kaam nahi karega
    r = client.post("/login", data={"email": "ali@example.com", "password": "secret123"})
    assert r.status_code == 429
    assert b"15 minutes" in r.data


def test_next_param_cannot_redirect_to_other_site(app, client):
    make_user(app)
    r = client.post("/login?next=https://evil.example/", data={"email": "ali@example.com", "password": "secret123"})
    assert r.headers["Location"].endswith("/create")


def test_next_param_local_path_works(app, client):
    make_user(app)
    r = client.post("/login?next=/create", data={"email": "ali@example.com", "password": "secret123"})
    assert r.headers["Location"].endswith("/create")


def test_google_button_says_not_set_up(client):
    r = client.get("/login")
    assert b"Continue with Google" in r.data
    assert b"coming soon" in r.data
    r = client.get("/login/google")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def _google_app(make_app, userinfo):
    app = make_app(GOOGLE_CLIENT_ID="id", GOOGLE_CLIENT_SECRET="secret")
    fake = MagicMock()
    fake.authorize_access_token.return_value = {"userinfo": userinfo}
    app.extensions["google_oauth"] = fake
    return app


def test_google_callback_creates_user(make_app):
    app = _google_app(make_app, {"sub": "g-123", "email": "Zara@gmail.com", "email_verified": True, "name": "Zara"})
    client = app.test_client()
    assert b"coming soon" not in client.get("/login").data

    r = client.get("/login/google/callback")
    assert r.headers["Location"].endswith("/create")
    with app.app_context():
        user = User.query.filter_by(email="zara@gmail.com").first()
        assert user.google_id == "g-123"
        assert user.password_hash is None
    assert client.get("/create").status_code == 200


def test_google_links_existing_email_account(make_app):
    app = _google_app(make_app, {"sub": "g-9", "email": "ali@example.com", "email_verified": True, "name": "Ali"})
    make_user(app)
    client = app.test_client()
    client.get("/login/google/callback")
    with app.app_context():
        assert User.query.count() == 1
        assert User.query.first().google_id == "g-9"


def test_google_unverified_email_rejected(make_app):
    app = _google_app(make_app, {"sub": "g-1", "email": "x@gmail.com", "email_verified": False})
    client = app.test_client()
    r = client.get("/login/google/callback")
    assert r.headers["Location"].endswith("/login")
    with app.app_context():
        assert User.query.count() == 0


def test_google_user_cannot_login_with_password(make_app):
    app = _google_app(make_app, {})
    with app.app_context():
        db.session.add(User(email="g@gmail.com", name="G", google_id="g-5"))
        db.session.commit()
    r = app.test_client().post("/login", data={"email": "g@gmail.com", "password": "anything"})
    assert b"created with Google" in r.data
