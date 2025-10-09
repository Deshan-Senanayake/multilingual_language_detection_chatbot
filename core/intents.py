from __future__ import annotations

import re

from typing import Dict, List, Optional, Tuple

from .lml import normalize_for_match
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


# -------------------------
# Intent pattern registry
# -------------------------
# Notes on Sinhala/Tamil choices:
# - These are practical, common phrases/keywords. Feel free to refine wording as you QA with native speakers.
# - Patterns are matched on normalized (lowercased, de-ZW, squashed) text.

EP_TERMS = {
    "en": ["episode", "ep", "e"],
    "si": ["කථාංගය", "කථාංග"],          # Sinhala
    "ta": ["அத்தியாயம்"],               # Tamil
}
_NAME_TERMS = {
    "en": ["name", "title", "called"],
    "si": ["නම", "මාතෘකාව", "නාමය"],
    "ta": ["பெயர்", "தலைப்பு"],
}
_SUMMARY_TERMS = {
    "en": ["summary", "plot", "about", "happens", "story"],
    "si": ["සාරාංශය", "කතාව", "සාරාංශ"],
    "ta": ["சுருக்கம்", "கதை"],
}

_EP_NUM_PAT = re.compile(r"(?:\bep?\s*(\d+)\b|\be\s*(\d+)\b|s\d+\s*e\s*(\d+)\b|\b(\d+)\b)")
# captures: "ep 3", "e3", "s01 e02", or bare "... 3 ..." (we only care if a number is present)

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

    # TV episode count (alias of ask_episodes)
    "ask_episode_count": {
        "en": ["how many episodes", "episodes count", "number of episodes", "total episodes"],
        "si": ["කීය්ද කතාංග", "කතාංග ගණන", "සමස්ත කතාංග"],
        "ta": ["எத்தனை அத்தியாயங்கள்", "அத்தியாயங்கள் எண்ணிக்கை", "மொத்த அத்தியாயங்கள்"]
    },

    # TV episode name/title
    "ask_episode_name": {
        "en": [
            "episode name", "episode title", "name of episode", "title of episode",
            "what is episode called", "episode names"

        ],
        "si": [
            "කථාංගය නම", "කථාංගය මාතෘකාව", "කථාංග නාමය"
        ],
        "ta": [
            "அத்தியாயம் பெயர்", "அத்தியாயம் தலைப்பு"
        ]
    },

    # TV episode summary
    "ask_episode_summary": {
        "en": [
            "episode summary", "plot of episode", "episode story", "what happens in episode",
            "episode summaries"

        ],
        "si": [
            "කථාංග සාරාංශය", "කථාංග කතාව", "කතාවේ සාරාංශය"
        ],
        "ta": [
            "அத்தியாயம் சுருக்கம்", "அத்தியாயம் கதை", "கதை சுருக்கம்"
        ]
    },

    # TV creator / showrunner
    "ask_created_by": {
        "en": [
            "created by", "who created", "who made", "showrunner", "who is the creator"
        ],
        "si": [
            "නිර්මාණය කළේ", "කව්රුන් විසින් නිර්මාණය කරන ලදි", "creator", "නිර්මාණය"
        ],
        "ta": [
            "உருவாக்கியவர்", "யார் உருவாக்கினார்", "ஷோரனர்", "உருவாக்குநர்", "creator"
        ]
    }
}


# -------------------------
# Intent priority (specific -> generic)
# -------------------------
# Higher in this list = checked earlier
INTENT_PRIORITY = [
    # TV per-episode specifics first
    "ask_episode_name",
    "ask_episode_summary",

    # TV creator should beat generic director (if user asks "who created")
    "ask_created_by",

    # Counts before generic 'episodes'
    "ask_episode_count",

    # Existing specifics
    "ask_director",
    "ask_cast",
    "ask_genre",
    "ask_runtime",
    "ask_release_date",
    "ask_ratings",
    "ask_awards",
    "ask_production",

    # TV structure
    "ask_seasons",
    "ask_episodes",

    # Most generic
    "ask_summary",
]



# -------------------------
# Detection helpers
# -------------------------



def list_intents() -> List[str]:
    """Return all supported intent keys."""
    return list(INTENTS.keys())


def _contains_any(t: str, terms: list[str]) -> bool:
    return any(normalize_for_match(x) in t for x in terms)

def _episode_specific_intent(t: str, lang: str) -> tuple[Optional[str], Optional[str]]:
    # If text mentions an episode (lang-specific term) + a number, prefer specific intents
    ep_hit = _contains_any(t, EP_TERMS.get(lang, []))
    has_num = bool(_EP_NUM_PAT.search(t))
    if not (ep_hit and has_num):
        return None, None

    # If it also mentions "name/title/called" -> ask_episode_name
    if _contains_any(t, _NAME_TERMS.get(lang, [])):
        return "ask_episode_name", "episode+name+num"

    # If it mentions "summary/plot/about/happens" -> ask_episode_summary
    if _contains_any(t, _SUMMARY_TERMS.get(lang, [])):
        return "ask_episode_summary", "episode+num"

    # If we got here, we detected an episode+num but not which detail;
    # fall back to summary as it’s safer, or return None to let generic scan continue.
    return None, None

def detect_intent(text: str, lang: str) -> Tuple[Optional[str], Optional[str]]:
    if not text or not lang:
        return None, None

    lang = lang.lower()
    t = normalize_for_match(text)

    # ---- NEW: episode-specific early hook ----
    ep_intent, ep_match = _episode_specific_intent(t, lang)
    if ep_intent:
        return ep_intent, ep_match

    # 1) Build ordered list: priority first, then any remaining intents
    seen = set()
    ordered_intents: List[str] = []
    for k in INTENT_PRIORITY:
        if k in INTENTS and k not in seen:
            ordered_intents.append(k)
            seen.add(k)
    for k in INTENTS.keys():
        if k not in seen:
            ordered_intents.append(k)
            seen.add(k)

    # 2) Try intents in priority order
    for intent in ordered_intents:
        pats = INTENTS.get(intent, {}).get(lang, [])
        if not pats:
            continue
        # Prefer longer patterns first to avoid substring shadowing
        pats_sorted = sorted(pats, key=lambda s: len(normalize_for_match(s)), reverse=True)
        for p in pats_sorted:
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


