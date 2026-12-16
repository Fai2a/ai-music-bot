from unittest.mock import MagicMock, patch

import pytest
import requests

from services import music
from services.music import MusicError, generate_music


def fake_response(status, content=b"", json_data=None):
    r = MagicMock()
    r.status_code = status
    r.content = content
    r.json.return_value = json_data or {}
    return r


def test_success_returns_bytes_and_sends_correct_request():
    with patch("services.music.requests.post", return_value=fake_response(200, b"MP3DATA")) as post:
        audio = generate_music("Instrumental test", 15, api_key="test-key")

    assert audio == b"MP3DATA"
    args, kwargs = post.call_args
    assert args[0] == "https://api.elevenlabs.io/v1/music"
    assert kwargs["json"]["force_instrumental"] is True
    assert kwargs["json"]["music_length_ms"] == 15000
    assert kwargs["json"]["model_id"] == "music_v2_5"
    assert kwargs["json"]["prompt"] == "Instrumental test"
    assert kwargs["headers"]["xi-api-key"] == "test-key"
    assert kwargs["params"]["output_format"] == "mp3_44100_128"
    assert kwargs["timeout"] == 300


def test_missing_key_makes_no_call():
    with patch("services.music.requests.post") as post:
        with pytest.raises(MusicError, match="key not found"):
            generate_music("x", 15, api_key="")
    post.assert_not_called()


@pytest.mark.parametrize("status, expected", [
    (401, "Invalid ElevenLabs API key"),
    (402, "credits"),
    (403, "credits"),
    (429, "Too many requests"),
    (500, "code 500"),
])
def test_error_codes_give_friendly_messages(status, expected):
    with patch("services.music.requests.post", return_value=fake_response(status)):
        with pytest.raises(MusicError, match=expected):
            generate_music("x", 15, api_key="k")


def test_422_shows_detail():
    detail = {"detail": [{"loc": ["body", "prompt"], "msg": "Prompt mentions an artist", "type": "value_error"}]}
    with patch("services.music.requests.post", return_value=fake_response(422, json_data=detail)):
        with pytest.raises(MusicError, match="Prompt mentions an artist"):
            generate_music("x", 15, api_key="k")


def test_network_error():
    with patch("services.music.requests.post", side_effect=requests.exceptions.ConnectionError()):
        with pytest.raises(MusicError, match="internet"):
            generate_music("x", 15, api_key="k")


def test_timeout_error():
    with patch("services.music.requests.post", side_effect=requests.exceptions.Timeout()):
        with pytest.raises(MusicError, match="too long"):
            generate_music("x", 15, api_key="k")


def test_model_is_music_v2_5():
    # Agar koi kabhi model badle to yeh test yaad dilaye
    assert music.MODEL_ID == "music_v2_5"
