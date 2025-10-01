from __future__ import annotations
from typing import Dict, Optional, Tuple, List
import json, os, re
from core.intents import detect_intent, detect_intent_any_lang
from core.entities import resolve_title
from core.answers import compose_answer

from core.detection import detect_language
from core.routing import choose_language
from core.intents import detect_intent
from core.entities import resolve_title
from core.answers import compose_answer
from core.intents import detect_intent, detect_intent_any_lang


from core.utils import (
    now_colombo, fmt_time_en, fmt_time_si, fmt_time_ta,
    fmt_date_en, fmt_date_si, fmt_date_ta
)

import regex as re

_SI_RX = re.compile(r"[\p{Script=Sinhala}]", re.UNICODE)
_TA_RX = re.compile(r"[\p{Script=Tamil}]", re.UNICODE)

def _script_forced_lang(message: str | None) -> str | None:
    if not message:
        return None
    # Prefer explicit script presence
    if _SI_RX.search(message):
        return "si"
    if _TA_RX.search(message):
        return "ta"
    return None

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
FAQ_PATH = os.path.join(DATA_DIR, "faq_unified.json")

def _normalize(text: str) -> str:
    t = (text or "").strip().lower()
    t = re.sub(r"[!?.,;:]+$", "", t)
    return t

# shared intents
INTENTS = {
    "greet": {
        "patterns": {
            "en": ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"],
            "si": ["හෙලෝ", "ආයුබෝවන්", "සුභ උදෑසනක්", "සුභ සන්ධ්‍යාවක්", "සුභ සවසක්",
                   "ayubowan", "hello ayubowan"],
            "ta": ["வணக்கம்", "காலை வணக்கம்", "மாலை வணக்கம்",
                   "vanakkam", "hi vanakkam"]
        },
        "response": {
            "en": "Hello! How can I help you today?",
            "si": "හෙලෝ! මම ඔබට කෙසේ උදව් කළ හැකිද?",
            "ta": "வணக்கம்! நான் உங்களுக்கு எப்படி உதவலாம்?"
        }
    },
    "bye": {
        "patterns": {
            "en": ["bye", "goodbye", "see you"],
            "si": ["ගමන් යන්නම්", "ආයෙත් හමු වෙමු", "හෙට හමුවෙමු"],
            "ta": ["பிரியாவிடை", "பை", "பின்னர் பார்க்கலாம்"]
        },
        "response": {
            "en": "Goodbye!",
            "si": "සුභ දවසක්!",
            "ta": "நன்றி! பிறகு சந்திப்போம்."
        }
    },
    "thanks": {
        "patterns": {
            "en": ["thanks", "thank you"],
            "si": ["ස්තුතියි", "ඔබට ස්තුතියි", "istuti", "istutiyi"],  # optional translit
            "ta": ["நன்றி", "ரொம்ப நன்றி", "nandri"]
        },
        "response": {
            "en": "You're welcome!",
            "si": "ඔබට ස්තුතියි!",
            "ta": "வரவேற்கிறேன்!"
        }
    },
    "time": {
        "patterns": {
            "en": ["what time is it now", "time now", "current time"],
            "si": ["වේලාව කීයද", "දැන් වේලාව කීයද"],
            "ta": ["இப்போது நேரம் என்ன", "நேரம் என்ன", "இப்போது நேரம்"]
        },
        "response": {  # functions will format actual time
            "en": None, "si": None, "ta": None
        }
    },
    "date": {
        "patterns": {
            "en": ["what's today's date", "what is today’s date", "today date", "todays date"],
            "si": ["අද දිනය කුමක්ද", "අද මොනවද දිනය", "අද දිනය"],
            "ta": ["இன்று தேதி என்ன", "இன்றைய தேதி என்ன", "இன்றைய தேதி"]
        },
        "response": {  # functions will format actual date
            "en": None, "si": None, "ta": None
        }
    }
}

def _load_faq() -> Dict:
    if not os.path.exists(FAQ_PATH):
        return {}
    with open(FAQ_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

FAQ = _load_faq()

def _match_from_list(text: str, patterns: List[str]) -> bool:
    t = _normalize(text)
    return any(p == t or p in t for p in patterns)  # exact or substring

def _match_intent(text: str, lang: str) -> Optional[str]:
    for name, spec in INTENTS.items():
        pats = spec["patterns"].get(lang) or []
        if _match_from_list(text, pats):
            return name
    return None

def _respond_intent(intent: str, lang: str) -> str:
    if intent == "time":
        dt = now_colombo()
        return {
            "en": fmt_time_en(dt),
            "si": fmt_time_si(dt),
            "ta": fmt_time_ta(dt)
        }[lang]
    if intent == "date":
        dt = now_colombo()
        return {
            "en": fmt_date_en(dt),
            "si": fmt_date_si(dt),
            "ta": fmt_date_ta(dt)
        }[lang]
    # static responses
    return INTENTS[intent]["response"][lang]

def _match_faq(text: str, lang: str) -> Optional[str]:
    t = _normalize(text)
    for _, entry in FAQ.items():
        pats = entry.get("patterns", {}).get(lang) or []
        if _match_from_list(t, pats):
            ans = entry.get("answer", {}).get(lang)
            if ans:
                return ans
    return None

def reply(text: str, lang: str) -> str:
    # FAQ first
    ans = _match_faq(text, lang)
    if ans:
        return ans
    # intents
    intent = _match_intent(text, lang)
    if intent:
        return _respond_intent(intent, lang)
    # fallback
    return {
        "en": "Sorry, I don't know that yet. Try a simpler question.",
        "si": "සමාවෙන්න, ඒ පිළිබඳ තවම තොරතුරු නැහැ. කරුණාකර සරල ප්‍රශ්නයක් අහන්න.",
        "ta": "மன்னிக்கவும், அதற்கான தகவல் இல்லை. தயவு செய்து எளிய கேள்வியை முயற்சிக்கவும்."
    }[lang]

# -*- coding: utf-8 -*


FALLBACK = {
    "en": "I couldn’t figure that out. Try asking like: “Who directed <title>?” or “<title> summary”.",
    "si": "එය හදුනාගත නොහැකි විය. “<ශීර්ෂය> අධ්‍යක්ෂණය කවුද?” නැතහොත් “<ශීර්ෂය> කතාව” ලෙස අහන්න.",
    "ta": "அதை புரிந்துகொள்ள முடியவில்லை. “<தலைப்பு> இயக்குனர் யார்?” அல்லது “<தலைப்பு> கதை” என்று கேளுங்கள்."
}

def reply_movie_tv(message: str, last_lang: str | None = None) -> tuple[str, str | None]:
    # 1) detect language (still useful for counts, but NOT for final output)
    det = detect_language(message or "")
    if isinstance(det, dict):
        det["text"] = message or ""

    router_lang = choose_language(det, last_lang=last_lang)  # may be en/si/ta

    # 2) Decide FINAL OUTPUT language per message (strict rule)
    forced = _script_forced_lang(message)
    if forced:
        answer_lang = forced                      # si or ta
    else:
        answer_lang = "en"                        # no SI/TA script -> English

    # 3) Intent detection
    # Try answer_lang first, then others; if English, keep en first to avoid TA/SI bleed-through
    if answer_lang == "en":
        intent_priority = ["en", "si", "ta"]
    else:
        # if SI/TA, try that first, then en, then the other local
        intent_priority = [answer_lang, "en", ("ta" if answer_lang == "si" else "si")]

    intent, _pat = None, None
    for lg in intent_priority:
        intent, _pat = detect_intent(message or "", lg)
        if intent:
            matched_lang = lg
            break
    else:
        # no intent found
        return (FALLBACK.get(answer_lang, FALLBACK["en"]), answer_lang)

    # 4) Entity resolution
    # Try in answer_lang first (matches script), then en, then the other local
    if answer_lang == "en":
        resolve_priority = ["en", "si", "ta"]
    else:
        resolve_priority = [answer_lang, "en", ("ta" if answer_lang == "si" else "si")]

    entity_id = None
    for lg in resolve_priority:
        entity_id = resolve_title(message or "", lg)
        if entity_id:
            break

    if not entity_id:
        hints = {
            "en": "Which title? Example: “Who directed Inception?”",
            "si": "කොයි ශීර්ෂය ද? උදා: “Inception අධ්‍යක්ෂණය කවුද?”",
            "ta": "எந்த தலைப்பு? உதாரணம்: “Inception இயக்குனர் யார்?”"
        }
        return (hints.get(answer_lang, hints["en"]), answer_lang)

    # 5) Compose answer in the FINAL answer_lang
    answer = compose_answer(intent, entity_id, answer_lang)
    return (answer, answer_lang)
