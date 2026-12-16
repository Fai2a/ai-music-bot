"""ElevenLabs Music API se baat karne wala hissa.

Docs: https://elevenlabs.io/docs/api-reference/music/compose
"""
import requests

from config import Config

API_URL = "https://api.elevenlabs.io/v1/music"
MODEL_ID = "music_v2_5"
OUTPUT_FORMAT = "mp3_44100_128"
TIMEOUT_SECONDS = 300


class MusicError(Exception):
    """Music na ban sakne ki wajah. Message English mein, user ko dikhane ke liye."""


def _detail_text(response):
    """422 error ke 'detail' se parhne layak message nikalta hai."""
    try:
        detail = response.json().get("detail")
    except ValueError:
        return ""
    if isinstance(detail, list):
        return "; ".join(str(d.get("msg", d)) if isinstance(d, dict) else str(d) for d in detail)
    if isinstance(detail, dict):
        return str(detail.get("message") or detail)
    return str(detail or "")


def generate_music(prompt, seconds, api_key=None):
    """Prompt bhej kar MP3 bytes wapas laata hai. Masla ho to MusicError."""
    api_key = api_key if api_key is not None else Config.ELEVENLABS_API_KEY
    if not api_key:
        raise MusicError("ElevenLabs API key not found. Add ELEVENLABS_API_KEY to your .env file.")

    body = {
        "prompt": prompt,
        "music_length_ms": int(seconds) * 1000,
        "model_id": MODEL_ID,
        "force_instrumental": True,  # hamesha True: koi awaaz/bol nahi
    }
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}

    try:
        response = requests.post(
            API_URL,
            params={"output_format": OUTPUT_FORMAT},
            headers=headers,
            json=body,
            timeout=TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        raise MusicError("ElevenLabs took too long to respond (5 minutes). Please try again later.")
    except requests.exceptions.RequestException:
        raise MusicError("Could not reach ElevenLabs. Please check your internet connection.")

    status = response.status_code
    if status == 200:
        return response.content
    if status == 401:
        raise MusicError("Invalid ElevenLabs API key. Please check the key in your .env file.")
    if status in (402, 403):
        raise MusicError("Out of ElevenLabs credits, or your plan does not include the Music API.")
    if status == 422:
        detail = _detail_text(response)
        raise MusicError("Invalid input" + (f": {detail}" if detail else "."))
    if status == 429:
        raise MusicError("Too many requests right now. Please try again in a moment.")
    raise MusicError(f"ElevenLabs returned an error (code {status}). Please try again later.")
