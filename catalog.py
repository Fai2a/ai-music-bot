"""Instruments, moods aur styles ki list.

Har item mein:
  - "name": website par dikhne wala naam (Roman Urdu)
  - "en":   English naam jo AI ko prompt mein bheja jata hai
"""

INSTRUMENT_GROUPS = {
    "Mashriqi (Eastern)": {
        "sitar": {"name": "Sitar", "en": "sitar"},
        "tabla": {"name": "Tabla", "en": "tabla"},
        "harmonium": {"name": "Harmonium", "en": "harmonium"},
        "bansuri": {"name": "Bansuri", "en": "bansuri bamboo flute"},
        "dhol": {"name": "Dhol", "en": "dhol drum"},
        "rubab": {"name": "Rubab", "en": "rubab"},
        "sarangi": {"name": "Sarangi", "en": "sarangi"},
        "santoor": {"name": "Santoor", "en": "santoor"},
        "shehnai": {"name": "Shehnai", "en": "shehnai"},
        "oud": {"name": "Oud", "en": "oud"},
        "tanpura": {"name": "Tanpura", "en": "tanpura drone"},
        "dholak": {"name": "Dholak", "en": "dholak"},
    },
    "Maghribi (Western)": {
        "piano": {"name": "Piano", "en": "piano"},
        "acoustic_guitar": {"name": "Acoustic Guitar", "en": "acoustic guitar"},
        "electric_guitar": {"name": "Electric Guitar", "en": "electric guitar"},
        "bass_guitar": {"name": "Bass Guitar", "en": "bass guitar"},
        "drums": {"name": "Drums", "en": "drum kit"},
        "violin": {"name": "Violin", "en": "violin"},
        "cello": {"name": "Cello", "en": "cello"},
        "saxophone": {"name": "Saxophone", "en": "saxophone"},
        "trumpet": {"name": "Trumpet", "en": "trumpet"},
        "harp": {"name": "Harp", "en": "harp"},
        "flute": {"name": "Flute", "en": "flute"},
        "clarinet": {"name": "Clarinet", "en": "clarinet"},
    },
    "Electronic / Orchestra": {
        "synthesizer": {"name": "Synthesizer", "en": "synthesizer"},
        "beats_808": {"name": "808 Beats", "en": "808 beats"},
        "ambient_pads": {"name": "Ambient Pads", "en": "ambient pads"},
        "string_orchestra": {"name": "String Orchestra", "en": "string orchestra"},
        "choir_pads": {"name": "Choir Pads (bina alfaaz)", "en": "wordless choir pads"},
        "cinematic_percussion": {"name": "Cinematic Percussion", "en": "cinematic percussion"},
    },
}

# Sab instruments ek hi dictionary mein (id -> info), dhoondne mein aasani ke liye
INSTRUMENTS = {
    key: info for group in INSTRUMENT_GROUPS.values() for key, info in group.items()
}

MOODS = {
    "calm": {"name": "Sukoon bhara (Calm)", "en": "calm and peaceful"},
    "happy": {"name": "Khushi wala (Happy)", "en": "happy and uplifting"},
    "sad": {"name": "Udaas (Sad)", "en": "sad and melancholic"},
    "romantic": {"name": "Romantic", "en": "romantic and tender"},
    "energetic": {"name": "Josh bhara (Energetic)", "en": "energetic and powerful"},
    "mysterious": {"name": "Pur-asraar (Mysterious)", "en": "mysterious and dark"},
    "epic": {"name": "Shandaar (Epic)", "en": "epic and grand"},
    "spiritual": {"name": "Roohani (Spiritual)", "en": "spiritual and devotional"},
}

STYLES = {
    "classical_raag": {"name": "Classical Raag", "en": "Indian classical raag"},
    "sufi": {"name": "Sufi", "en": "Sufi devotional"},
    "qawwali": {"name": "Qawwali-style (sirf saaz)", "en": "qawwali-style instrumental with rhythmic handclaps"},
    "lofi": {"name": "Lo-fi", "en": "lo-fi chill"},
    "film_score": {"name": "Film Score", "en": "cinematic film score"},
    "jazz": {"name": "Jazz", "en": "jazz"},
    "rock": {"name": "Rock", "en": "rock"},
    "electronic": {"name": "Electronic", "en": "electronic"},
    "ambient": {"name": "Ambient", "en": "ambient"},
    "folk": {"name": "Folk (Lok)", "en": "folk"},
    "hiphop": {"name": "Hip-hop Beat", "en": "hip-hop instrumental beat"},
}

# Hadood (limits)
MIN_INSTRUMENTS, MAX_INSTRUMENTS = 1, 6
MIN_BPM, MAX_BPM = 50, 180
MIN_SECONDS, MAX_SECONDS = 10, 180
MAX_EXTRA_CHARS = 300
