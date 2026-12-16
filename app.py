"""AI Music Bot - Flask app."""
import os
import re
import uuid

from flask import Flask, abort, jsonify, render_template, request, send_from_directory

import catalog
from config import Config
from services import music
from services.prompts import ValidationError, build_prompt, validate_settings

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME_RE = re.compile(r"^[0-9a-f]{32}\.mp3$")


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["GENERATED_DIR"] = os.path.join(BASE_DIR, "generated")
    if overrides:
        app.config.update(overrides)

    @app.route("/")
    def home():
        return render_template(
            "index.html",
            groups=catalog.INSTRUMENT_GROUPS,
            moods=catalog.MOODS,
            styles=catalog.STYLES,
            c=catalog,
        )

    @app.post("/generate")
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
