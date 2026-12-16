"""AI Music Bot - Flask app."""
import os
import re
import uuid

from flask import (Flask, abort, flash, jsonify, redirect, render_template, request,
                   send_from_directory, url_for)
from flask_login import LoginManager, current_user, login_required
from flask_wtf.csrf import CSRFError, CSRFProtect

import catalog
from auth import bp as auth_bp
from auth import init_auth
from config import Config
from models import User, db
from services import music
from services.prompts import ValidationError, build_prompt, validate_settings

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME_RE = re.compile(r"^[0-9a-f]{32}\.mp3$")


def _wants_json():
    return request.path.startswith("/generate") or request.is_json


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["GENERATED_DIR"] = os.path.join(BASE_DIR, "generated")
    if overrides:
        app.config.update(overrides)

    # Database
    db.init_app(app)
    os.makedirs(app.instance_path, exist_ok=True)
    with app.app_context():
        db.create_all()

    # CSRF: har form/request ke saath ek khufia token, taake dusri website jaali request na bhej sake
    CSRFProtect(app)

    # Login system
    login_manager = LoginManager(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Music banane ke liye pehle login karein."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        if _wants_json():
            return jsonify(error="Pehle login karein."), 401
        flash(login_manager.login_message, "info")
        return redirect(url_for("auth.login", next=request.path))

    @app.errorhandler(CSRFError)
    def csrf_error(e):
        msg = "Page purana ho gaya hai. Page refresh karke dobara koshish karein."
        if _wants_json():
            return jsonify(error=msg), 400
        flash(msg, "error")
        return redirect(request.referrer or url_for("home"))

    init_auth(app)
    app.register_blueprint(auth_bp)

    @app.route("/")
    def home():
        return render_template("home.html", groups=catalog.INSTRUMENT_GROUPS)

    @app.route("/create")
    @login_required
    def create():
        return render_template(
            "create.html",
            groups=catalog.INSTRUMENT_GROUPS,
            moods=catalog.MOODS,
            styles=catalog.STYLES,
            c=catalog,
        )

    @app.post("/generate")
    @login_required
    def generate():
        try:
            settings = validate_settings(request.get_json(silent=True))
        except ValidationError as e:
            return jsonify(error=str(e)), 400

        prompt = build_prompt(
            settings["instruments"], settings["mood"], settings["style"],
            settings["bpm"], settings["extra"],
        )
        try:
            audio = music.generate_music(prompt, settings["seconds"])
        except music.MusicError as e:
            return jsonify(error=str(e), prompt=prompt), 502

        folder = app.config["GENERATED_DIR"]
        os.makedirs(folder, exist_ok=True)
        file_name = uuid.uuid4().hex + ".mp3"
        with open(os.path.join(folder, file_name), "wb") as f:
            f.write(audio)

        return jsonify(url=f"/music/{file_name}", prompt=prompt, settings=settings)

    @app.route("/music/<file_name>")
    @login_required
    def serve_music(file_name):
        if not FILE_NAME_RE.match(file_name):
            abort(404)
        as_download = request.args.get("download") == "1"
        return send_from_directory(
            app.config["GENERATED_DIR"], file_name,
            mimetype="audio/mpeg",
            as_attachment=as_download,
            download_name="ai-music.mp3" if as_download else None,
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
