# -*- coding: utf-8 -*-
"""
Movie/TV intents for EN • SI • TA with simple, robust pattern matching.

Intents covered:
- ask_summary
- ask_director
- ask_cast
- ask_genre
- ask_runtime
- ask_release_date
- ask_ratings
- ask_awards
- ask_production
- ask_seasons      (TV-specific)
- ask_episodes     (TV-specific)

Usage:
    from core.intents import detect_intent, list_intents

    intent, matched = detect_intent("Who directed Inception?", lang="en")
    # intent -> "ask_director", matched -> "who directed"
"""

from __future__ import annotations
from typing import Dict, List, Optional, Tuple

from .lml import normalize_for_match

# -------------------------
# Intent pattern registry
# -------------------------
# Notes on Sinhala/Tamil choices:
# - These are practical, common phrases/keywords. Feel free to refine wording as you QA with native speakers.
# - Patterns are matched on normalized (lowercased, de-ZW, squashed) text.

INTENTS: Dict[str, Dict[str, List[str]]] = {
    "ask_summary": {
        "en": [
            "summary", "plot", "story", "what is it about", "what's it about",
            "tell me about", "synopsis", "what happens in"
        ],
        "si": [
            "කතාව", "කථා සාරාංශය", "සාරාංශය", "කථා වස්තුව", "කතාව ගැන", "විස්තර දෙන්න"
        ],
        "ta": [
            "சுருக்கம்", "கதை", "கதை சுருக்கம்", "பற்றி சொல்லுங்கள்",
            "சினோப்சிஸ்", "எதைப் பற்றி", "story", "summary"
        ]
    },

    "ask_director": {
        "en": [
            "who directed", "director of", "who is the director", "directed by"
        ],
        "si": [
            "අධ්‍යක්ෂණය", "අධ්‍යක්ෂකයා කවුද", "ඩිරෙක්ටර් කවුද", "කවුරුන් විසින් අධ්‍යක්ෂණය කරන ලදී",
            "directed by",
            "director"
        ],
        "ta": [
            "யார் இயக்கினார்", "இயக்குனர் யார்", "இயக்கம்", "இயக்குனர்",  # ← added bare keyword
            "directed by", "director"
        ]
    },

    "ask_cast": {
        "en": [
            "cast", "who acted", "who stars", "actors", "starring", "who is in it"
        ],
        "si": [
            "නළුවන්", "කාස්ට්", "කවුදා නළුවන්", "නළු කොව", "නිළියෝ", "starring"
        ],
        "ta": [
            "நடிகர்கள்", "யார் நடித்துள்ளனர்", "காஸ்ட்", "starring", "யார் யார்",
            "cast", "who acted", "who stars", "actors", "starring", "who is in it"
        ]
    },

    "ask_genre": {
        "en": [
            "genre", "what genre", "category", "type of movie", "what type is it"
        ],
        "si": [
            "වර්ගය", "ජානර්", "ජනර", "වර්ග", "කෙසේ වර්ගීකාරණය කරන ලද්දේ",
            "genre"
        ],
        "ta": [
            "வகை", "ஜானர்", "எந்த வகை", "பிரிவு", "genre",
            "genre", "what genre", "category", "type of movie", "what type is it"
        ]
    },

    "ask_runtime": {
        "en": [
            "runtime", "how long", "duration", "run time", "length of the movie", "length"
        ],
        "si": [
            "කාලය", "කාල පරාසය", "Runtime", "කීය ද කාලය", "මිනිත්තු", "දුර"
        ],
        "ta": [
            "நேரம்", "எவ்வளவு நீளம்", "அவகாசம்", "runtime", "minutes", "நீளம்",
            "runtime", "how long", "duration", "run time", "length of the movie", "length"
        ]
    },

    "ask_release_date": {
        "en": [
            "release date", "when released", "when did it release", "premiere", "aired on"
        ],
        "si": [
            "නිකුත් කළ දිනය", "රిలීස් දිනය", "කවදා නිකුත් වුණේ", "පෙරදසුන", "ප්‍රදರ್ಶನයට"
        ],
        "ta": [
            "வெளியீட்டு தேதி", "எப்போது வெளியானது", "ரிலீஸ் டேட்", "பிரிமியர்", "ஒளிபரப்பான தேதி",
            "release date", "when released", "when did it release", "premiere", "aired on"
        ]
    },

    "ask_ratings": {
        "en": [
            "ratings", "imdb rating", "rotten tomatoes", "metacritic", "score", "imdb"
        ],
        "si": [
            "ඇගයීම්",           # generic "ratings"
            "ඇගයීම",            # "rating" (singular)
            "අගය",              # value/rating
            "IMDB",              # Latin IMDB
            "imdb",              # lowercase normalized
            "අයි එම් ඩි බී",     # Sinhala spelling for IMDB
            "රොට්න් ටොමටෝස්",   # Rotten Tomatoes (Sinhala)
            "මෙටාක්‍රිටික්",     # Metacritic
            "score", "ස්කෝරය"    # score (en + si)
        ],
        "ta": [
            "மதிப்பீடுகள்", "மதிப்பீடு", "imdb", "ஐஎம்டிபி",
            "rotten tomatoes", "மெட்டாகிரிட்டிக்", "score", "ஸ்கோர்"
        ]
    },

    "ask_awards": {
        "en": [
            "awards", "oscars", "academy awards", "nominations", "won any awards"
        ],
        "si": [
            "සම්මාන", "ඔස්කාර්", "අකැඩමි සම්මාන", "නියෝජන", "ජයග්‍රහණ"
        ],
        "ta": [
            "விருதுகள்", "ஆஸ்கார்", "அகாடமி விருது", "நாமினேஷன்", "வென்ற விருதுகள்",
            "awards", "oscars", "academy awards", "nominations", "won any awards"
        ]
    },

    "ask_production": {
        "en": [
            "production", "studio", "produced by", "which studio", "production company"
        ],
        "si": [
            "නිෂ්පාදනය", "ස්ටූඩියෝ", "කවුරුන් විසින් නිෂ්පාදනය", "නිෂ්පාදන සමාගම", "studio"
        ],
        "ta": [
            "தயாரிப்பு", "ஸ்டுடியோ", "யார் தயாரித்தனர்", "தயாரிப்பு நிறுவனம்", "studio",
            "production", "studio", "produced by", "which studio", "production company"
        ]
    },

    # --- TV specific ---
    "ask_seasons": {
        "en": [
            "seasons", "how many seasons", "number of seasons"
        ],
        "si": [
            "කාලවල", "season ගණන", "කීයද seasons", "කාලවල ගණන"
        ],
        "ta": [
            "பருவங்கள்", "எத்தனை seasons", "பருவ எண்", "பருவங்கள் எத்தனை",
            "seasons", "how many seasons", "number of seasons"
        ]
    },

    "ask_episodes": {
        "en": [
            "episodes", "how many episodes", "number of episodes", "episode list"
        ],
        "si": [
            "කතාංග", "episodes", "කතාංග ගණන", "කොපමණ කතාංග"
        ],
        "ta": [
            "அத்தியாயங்கள்", "episodes", "எத்தனை அத்தியாயங்கள்", "episode பட்டியல்",
            "episodes", "how many episodes", "number of episodes", "episode list"
        ]
    },
}


# -------------------------
# Detection helpers
# -------------------------



def list_intents() -> List[str]:
    """Return all supported intent keys."""
    return list(INTENTS.keys())


def detect_intent(text: str, lang: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Detect an intent for the given language.
    Returns: (intent_key | None, matched_pattern | None)
    """
    if not text or not lang:
        return None, None

    lang = lang.lower()
    t = normalize_for_match(text)

    for intent, lang_map in INTENTS.items():
        pats = lang_map.get(lang, [])
        for p in pats:
            if not p:
                continue
            # normalize pattern as well to avoid Unicode/punctuation mismatches
            np = normalize_for_match(p)
            if np and np in t:
                return intent, p  # return original pattern for debugging

    return None, None


def detect_intent_any_lang(text: str, lang_priority: List[str]) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Try to detect intent by checking multiple languages in priority order.
    Returns: (intent_key | None, matched_pattern | None, matched_lang | None)
    """
    if not text:
        return None, None, None
    for lg in lang_priority:
        intent, pat = detect_intent(text, lg)
        if intent:
            return intent, pat, lg
    return None, None, None


