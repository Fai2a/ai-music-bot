import os
from unittest.mock import patch

import pytest

from services.music import MusicError

GOOD = {
    "instruments": ["sitar", "tabla"],
    "mood": "calm",
    "style": "classical_raag",
    "bpm": 90,
    "seconds": 15,
    "extra": "",
}


def test_home_page_for_guests(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Muft account banayein" in r.data
    assert b"Sitar" in r.data


def test_studio_requires_login(client):
    r = client.get("/create")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]


def test_studio_shows_instruments(logged_in):
    r = logged_in.get("/create")
    assert r.status_code == 200
    assert b"Sitar" in r.data
    assert b"Music banayein" in r.data


def test_generate_requires_login(client):
    with patch("services.music.generate_music") as gen:
        r = client.post("/generate", json=GOOD)
    assert r.status_code == 401
    assert "login" in r.get_json()["error"]
    gen.assert_not_called()


def test_generate_saves_mp3_and_returns_url(logged_in, app):
    with patch("services.music.generate_music", return_value=b"MP3DATA") as gen:
        r = logged_in.post("/generate", json=GOOD)

    assert r.status_code == 200
    data = r.get_json()
    assert data["prompt"].startswith("Instrumental")
    gen.assert_called_once()
    assert gen.call_args[0][1] == 15

    file_name = data["url"].rsplit("/", 1)[1]
    with open(os.path.join(app.config["GENERATED_DIR"], file_name), "rb") as f:
        assert f.read() == b"MP3DATA"

    played = logged_in.get(data["url"])
    assert played.status_code == 200
    assert played.data == b"MP3DATA"
    played.close()

    downloaded = logged_in.get(data["url"] + "?download=1")
    assert "attachment" in downloaded.headers["Content-Disposition"]
    downloaded.close()


def test_invalid_input_makes_no_api_call(logged_in):
    with patch("services.music.generate_music") as gen:
        r = logged_in.post("/generate", json={**GOOD, "seconds": 999})
    assert r.status_code == 400
    assert "seconds" in r.get_json()["error"]
    gen.assert_not_called()


def test_no_json_body_rejected(logged_in):
    r = logged_in.post("/generate", data="not json")
    assert r.status_code == 400


def test_music_error_shown_to_user(logged_in, app):
    with patch("services.music.generate_music", side_effect=MusicError("ElevenLabs API key ghalat hai.")):
        r = logged_in.post("/generate", json=GOOD)
    assert r.status_code == 502
    assert "ghalat" in r.get_json()["error"]
    folder = app.config["GENERATED_DIR"]
    assert not os.path.exists(folder) or os.listdir(folder) == []


@pytest.mark.parametrize("name", ["../app.py", "abc.mp3", "..%2Fapp.py"])
def test_music_route_blocks_bad_names(logged_in, name):
    assert logged_in.get(f"/music/{name}").status_code == 404


def test_csrf_blocks_generate_without_token(make_app):
    app = make_app(WTF_CSRF_ENABLED=True)
    client = app.test_client()
    from tests.conftest import make_user
    make_user(app)
    # Login form bhi CSRF maangta hai, is liye session seedha set karte hain
    with client.session_transaction() as s:
        s["_user_id"] = "1"
        s["_fresh"] = True
    with patch("services.music.generate_music") as gen:
        r = client.post("/generate", json=GOOD)
    assert r.status_code == 400
    assert "refresh" in r.get_json()["error"]
    gen.assert_not_called()
