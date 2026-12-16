"""User ki settings check karna aur AI ke liye prompt banana."""
import catalog


class ValidationError(ValueError):
    """Ghalat input. Message Roman Urdu mein hota hai taake user ko dikhaya ja sake."""


def _to_int(value, label):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} ek number hona chahiye.")


def validate_settings(data):
    """Form ka data check karta hai. Sahi ho to saaf settings wapas deta hai,
    warna ValidationError (Roman Urdu message ke saath)."""
    if not isinstance(data, dict):
        raise ValidationError("Data sahi shakal mein nahi aaya.")

    instruments = data.get("instruments") or []
    if not isinstance(instruments, list):
        raise ValidationError("Instruments ki list sahi nahi hai.")
    unknown = [i for i in instruments if i not in catalog.INSTRUMENTS]
    if unknown:
        raise ValidationError("Kuch instruments hamari list mein nahi hain: " + ", ".join(map(str, unknown)))
    instruments = list(dict.fromkeys(instruments))  # duplicates hatao, tarteeb wahi rahe
    if len(instruments) < catalog.MIN_INSTRUMENTS:
        raise ValidationError("Kam se kam 1 instrument chunein.")
    if len(instruments) > catalog.MAX_INSTRUMENTS:
        raise ValidationError(f"Zyada se zyada {catalog.MAX_INSTRUMENTS} instruments chun sakte hain.")

    mood = data.get("mood")
    if mood not in catalog.MOODS:
        raise ValidationError("Mood list mein se chunein.")

    style = data.get("style")
    if style not in catalog.STYLES:
        raise ValidationError("Style list mein se chunein.")

    bpm = _to_int(data.get("bpm"), "Tempo (BPM)")
    if not catalog.MIN_BPM <= bpm <= catalog.MAX_BPM:
        raise ValidationError(f"Tempo {catalog.MIN_BPM} se {catalog.MAX_BPM} BPM ke darmiyan hona chahiye.")

    seconds = _to_int(data.get("seconds"), "Lambai (seconds)")
    if not catalog.MIN_SECONDS <= seconds <= catalog.MAX_SECONDS:
        raise ValidationError(f"Lambai {catalog.MIN_SECONDS} se {catalog.MAX_SECONDS} seconds ke darmiyan honi chahiye.")

    extra = data.get("extra") or ""
    if not isinstance(extra, str):
        raise ValidationError("'Aur kuch?' wala text sahi nahi hai.")
    extra = " ".join(extra.split())  # faltu spaces aur new lines hatao
    if len(extra) > catalog.MAX_EXTRA_CHARS:
        raise ValidationError(f"'Aur kuch?' mein zyada se zyada {catalog.MAX_EXTRA_CHARS} haroof likhein.")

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
