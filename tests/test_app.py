import os
from unittest.mock import patch

import pytest

from app import create_app
from services.music import MusicError

GOOD = {
    "instruments": ["sitar", "tabla"],
    "mood": "calm",
    "style": "classical_raag",
    "bpm": 90,
    "seconds": 15,
    "extra": "",
}


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "GENERATED_DIR": str(tmp_path)})
    return app.test_client()


def test_home_page_shows_instruments(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Sitar" in r.data
    assert b"Music banayein" in r.data


def test_generate_saves_mp3_and_returns_url(client, tmp_path):
    with patch("services.music.generate_music", return_value=b"MP3DATA") as gen:
        r = client.post("/generate", json=GOOD)

    assert r.status_code == 200
    data = r.get_json()
    assert data["prompt"].startswith("Instrumental")
    gen.assert_called_once()
    assert gen.call_args[0][1] == 15

    file_name = data["url"].rsplit("/", 1)[1]
    assert (tmp_path / file_name).read_bytes() == b"MP3DATA"

    played = client.get(data["url"])
    assert played.status_code == 200
    assert played.data == b"MP3DATA"
    played.close()

    downloaded = client.get(data["url"] + "?download=1")
    assert "attachment" in downloaded.headers["Content-Disposition"]
    downloaded.close()


def test_invalid_input_makes_no_api_call(client):
    with patch("services.music.generate_music") as gen:
        r = client.post("/generate", json={**GOOD, "seconds": 999})
    assert r.status_code == 400
    assert "seconds" in r.get_json()["error"]
    gen.assert_not_called()


def test_no_json_body_rejected(client):
    r = client.post("/generate", data="not json")
    assert r.status_code == 400


def test_music_error_shown_to_user(client, tmp_path):
    with patch("services.music.generate_music", side_effect=MusicError("ElevenLabs API key ghalat hai.")):
        r = client.post("/generate", json=GOOD)
    assert r.status_code == 502
    assert "ghalat" in r.get_json()["error"]
    assert os.listdir(tmp_path) == []


@pytest.mark.parametrize("name", ["../app.py", "abc.mp3", "..%2Fapp.py"])
def test_music_route_blocks_bad_names(client, name):
    assert client.get(f"/music/{name}").status_code == 404
