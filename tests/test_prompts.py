import pytest

from services.prompts import ValidationError, build_prompt, validate_settings


def good_data(**changes):
    data = {
        "instruments": ["sitar", "tabla"],
        "mood": "calm",
        "style": "classical_raag",
        "bpm": 90,
        "seconds": 15,
        "extra": "slow intro",
    }
    data.update(changes)
    return data


def test_valid_settings_pass():
    s = validate_settings(good_data())
    assert s["instruments"] == ["sitar", "tabla"]
    assert s["seconds"] == 15


def test_extra_whitespace_cleaned_and_duplicates_removed():
    s = validate_settings(good_data(extra="  slow \n intro  ", instruments=["sitar", "sitar"]))
    assert s["extra"] == "slow intro"
    assert s["instruments"] == ["sitar"]


@pytest.mark.parametrize("changes", [
    {"instruments": []},
    {"instruments": ["kazoo"]},
    {"instruments": ["sitar", "tabla", "piano", "drums", "violin", "cello", "harp"]},
    {"instruments": "sitar"},
    {"mood": "angry"},
    {"style": "polka"},
    {"bpm": 49},
    {"bpm": 181},
    {"bpm": "fast"},
    {"seconds": 9},
    {"seconds": 181},
    {"extra": "x" * 301},
])
def test_invalid_settings_rejected(changes):
    with pytest.raises(ValidationError):
        validate_settings(good_data(**changes))


def test_none_data_rejected():
    with pytest.raises(ValidationError):
        validate_settings(None)


def test_prompt_starts_with_instrumental_and_no_vocals():
    p = build_prompt(["sitar", "tabla"], "calm", "classical_raag", 90, "")
    assert p.startswith("Instrumental ")
    assert "no vocals, no singing." in p
    assert "sitar and tabla" in p
    assert "90 BPM" in p
    assert "calm and peaceful" in p


def test_prompt_includes_extra_and_lists_instruments():
    p = build_prompt(["sitar", "tabla", "piano"], "happy", "lofi", 100, "rainy evening")
    assert "sitar, tabla and piano" in p
    assert p.endswith("rainy evening")
