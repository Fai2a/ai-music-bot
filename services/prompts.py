"""User ki settings check karna aur AI ke liye prompt banana."""
import catalog


class ValidationError(ValueError):
    """Ghalat input. Message English mein hota hai taake user ko dikhaya ja sake."""


def _to_int(value, label):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number.")


def validate_settings(data):
    """Form ka data check karta hai. Sahi ho to saaf settings wapas deta hai,
    warna ValidationError (English message ke saath)."""
    if not isinstance(data, dict):
        raise ValidationError("Invalid request data.")

    instruments = data.get("instruments") or []
    if not isinstance(instruments, list):
        raise ValidationError("Invalid instrument list.")
    unknown = [i for i in instruments if i not in catalog.INSTRUMENTS]
    if unknown:
        raise ValidationError("Unknown instruments: " + ", ".join(map(str, unknown)))
    instruments = list(dict.fromkeys(instruments))  # duplicates hatao, tarteeb wahi rahe
    if len(instruments) < catalog.MIN_INSTRUMENTS:
        raise ValidationError("Please choose at least 1 instrument.")
    if len(instruments) > catalog.MAX_INSTRUMENTS:
        raise ValidationError(f"You can choose up to {catalog.MAX_INSTRUMENTS} instruments.")

    mood = data.get("mood")
    if mood not in catalog.MOODS:
        raise ValidationError("Please choose a mood from the list.")

    style = data.get("style")
    if style not in catalog.STYLES:
        raise ValidationError("Please choose a style from the list.")

    bpm = _to_int(data.get("bpm"), "Tempo (BPM)")
    if not catalog.MIN_BPM <= bpm <= catalog.MAX_BPM:
        raise ValidationError(f"Tempo must be between {catalog.MIN_BPM} and {catalog.MAX_BPM} BPM.")

    seconds = _to_int(data.get("seconds"), "Length (seconds)")
    if not catalog.MIN_SECONDS <= seconds <= catalog.MAX_SECONDS:
        raise ValidationError(f"Length must be between {catalog.MIN_SECONDS} and {catalog.MAX_SECONDS} seconds.")

    extra = data.get("extra") or ""
    if not isinstance(extra, str):
        raise ValidationError("Extra details must be text.")
    extra = " ".join(extra.split())  # faltu spaces aur new lines hatao
    if len(extra) > catalog.MAX_EXTRA_CHARS:
        raise ValidationError(f"Extra details can be at most {catalog.MAX_EXTRA_CHARS} characters.")

    return {
        "instruments": instruments,
        "mood": mood,
        "style": style,
        "bpm": bpm,
        "seconds": seconds,
        "extra": extra,
    }


def build_prompt(instruments, mood, style, bpm, extra=""):
    """Settings se English prompt banata hai. Hamesha 'Instrumental ... no vocals, no singing.' se shuru."""
    inst_en = [catalog.INSTRUMENTS[i]["en"] for i in instruments]
    if len(inst_en) == 1:
        inst_text = inst_en[0]
    else:
        inst_text = ", ".join(inst_en[:-1]) + " and " + inst_en[-1]

    style_en = catalog.STYLES[style]["en"]
    mood_en = catalog.MOODS[mood]["en"]

    prompt = (
        f"Instrumental {style_en} track, no vocals, no singing. "
        f"Featuring {inst_text}. "
        f"Mood: {mood_en}. "
        f"Tempo around {bpm} BPM."
    )
    if extra:
        prompt += f" {extra.strip()}"
    return prompt
