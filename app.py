"""AI Music Bot - Flask app (Phase 0: sirf Hello page)."""
from flask import Flask

from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    @app.route("/")
    def home():
        return "<h1>Hello! AI Music Bot chal raha hai 🎵</h1>"

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
