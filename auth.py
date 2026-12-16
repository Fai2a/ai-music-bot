"""Login, signup, logout aur Google login."""
import time
from urllib.parse import urlparse

from authlib.integrations.flask_client import OAuth
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, StringField
from wtforms.validators import DataRequired, Email, EqualTo, Length

from models import User, db

bp = Blueprint("auth", __name__)

# Ghalat password ki hadd: 15 minute mein 5 ghalat koshishein, phir ruk jao
MAX_FAILED = 5
LOCK_SECONDS = 15 * 60
_failed = {}  # (ip, email) -> [waqt, waqt, ...]


class SignupForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired("Please enter your name."), Length(max=100)])
    email = EmailField("Email", validators=[DataRequired("Please enter your email."), Email("Please enter a valid email address.")])
    password = PasswordField("Password", validators=[
        DataRequired("Please enter a password."),
        Length(min=8, max=128, message="Password must be at least 8 characters."),
    ])
    confirm = PasswordField("Confirm password", validators=[
        DataRequired("Please confirm your password."),
        EqualTo("password", "Passwords do not match."),
    ])


class LoginForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired("Please enter your email."), Email("Please enter a valid email address.")])
    password = PasswordField("Password", validators=[DataRequired("Please enter your password.")])
    remember = BooleanField("Remember me")


def init_auth(app):
    oauth = OAuth(app)
    google = None
    if app.config.get("GOOGLE_CLIENT_ID") and app.config.get("GOOGLE_CLIENT_SECRET"):
        google = oauth.register(
            name="google",
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )
    app.extensions["google_oauth"] = google

    @app.context_processor
    def inject_google():
        return {"google_enabled": google_enabled()}


def _google():
    return current_app.extensions.get("google_oauth")


def google_enabled():
    return _google() is not None


def _safe_next(target):
    """Sirf apni hi website ke andar redirect karo (dusri site par bhejna khatarnak hai)."""
    if not target:
        return None
    parts = urlparse(target)
    if parts.scheme or parts.netloc or not target.startswith("/") or target.startswith("//"):
        return None
    return target


def _key(email):
    return (request.remote_addr or "?", (email or "").strip().lower())


def _is_locked(email):
    now = time.time()
    attempts = [t for t in _failed.get(_key(email), []) if now - t < LOCK_SECONDS]
    _failed[_key(email)] = attempts
    return len(attempts) >= MAX_FAILED


def _record_failure(email):
    _failed.setdefault(_key(email), []).append(time.time())


def _clear_failures(email):
    _failed.pop(_key(email), None)


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("create"))
    form = SignupForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            form.email.errors.append("An account with this email already exists. Please log in.")
        else:
            user = User(email=email, name=form.name.data.strip())
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash(f"Welcome, {user.name}! Your account is ready.", "success")
            return redirect(url_for("create"))
    return render_template("signup.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("create"))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if _is_locked(email):
            flash("Too many failed attempts. Please try again in 15 minutes.", "error")
            return render_template("login.html", form=form), 429
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(form.password.data):
            _clear_failures(email)
            login_user(user, remember=form.remember.data)
            return redirect(_safe_next(request.args.get("next")) or url_for("create"))
        _record_failure(email)
        if user and not user.password_hash:
            flash("This account was created with Google. Please use 'Continue with Google'.", "error")
        else:
            flash("Incorrect email or password.", "error")
    return render_template("login.html", form=form)


@bp.post("/logout")
def logout():
    logout_user()
    flash("You have been logged out. See you soon!", "success")
    return redirect(url_for("home"))


@bp.route("/login/google")
def google_login():
    if not google_enabled():
        flash("Google sign-in is not set up yet. Please use email for now.", "error")
        return redirect(url_for("auth.login"))
    redirect_uri = url_for("auth.google_callback", _external=True)
    return _google().authorize_redirect(redirect_uri)


@bp.route("/login/google/callback")
def google_callback():
    if not google_enabled():
        return redirect(url_for("auth.login"))
    try:
        token = _google().authorize_access_token()
    except Exception:
        current_app.logger.warning("Google login fail hua")
        flash("Google sign-in could not be completed. Please try again.", "error")
        return redirect(url_for("auth.login"))

    info = token.get("userinfo") or {}
    if not info.get("email") or not info.get("email_verified"):
        flash("Google did not provide a verified email. Please sign up with email.", "error")
        return redirect(url_for("auth.login"))

    email = info["email"].strip().lower()
    user = User.query.filter_by(google_id=info["sub"]).first()
    if user is None:
        user = User.query.filter_by(email=email).first()
        if user is None:
            user = User(email=email, name=(info.get("name") or email.split("@")[0])[:100])
            db.session.add(user)
        user.google_id = info["sub"]
        db.session.commit()

    login_user(user)
    flash(f"Welcome, {user.name}!", "success")
    return redirect(url_for("create"))
