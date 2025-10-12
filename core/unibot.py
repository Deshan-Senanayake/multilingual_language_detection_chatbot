# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Dict, Optional, Tuple, List
import json, os

# External deps
import regex as re  # supports \p{Script=...}

# Core pipeline
from core.intents import detect_intent
from core.entities import resolve_title
from core.answers import compose_answer
from core.detection import detect_language
from core.routing import choose_language

# Utilities (time/date formatting)
from core.utils import (
    now_colombo, fmt_time_en, fmt_time_si, fmt_time_ta,
    fmt_date_en, fmt_date_si, fmt_date_ta
)

# For TV-first resolve
from core.lml import load_kb, normalize_title  # <— NEW


DEBUG_MODE = False  # set False to silence logs

def debug_log(*args):
    if DEBUG_MODE:
        print("[DEBUG]", *args)



# -------------------------------------------------------------------
# Script detection (forces SI/TA output if native script is present)
# -------------------------------------------------------------------
_SI_RX = re.compile(r"[\p{Script=Sinhala}]", re.UNICODE)
_TA_RX = re.compile(r"[\p{Script=Tamil}]", re.UNICODE)

def _script_forced_lang(message: str | None) -> str | None:
    if not message:
        return None
    if _SI_RX.search(message):
        return "si"
    if _TA_RX.search(message):
        return "ta"
    return None

# -------------------------------------------------------------------
# Episode number extractor (robust)
# Accepts: "episode 3", "episode   03", "ep 3", "e3",
#          "S1 E2", "S01E05", "S2E10", "E05"
# -------------------------------------------------------------------
_EP_NUM_PAT = re.compile(
    r"(?i)\b(?:episode|ep|e)\b[^\d]{0,8}(\d+)"
    r"|(?i)\bs\d+\s*e\s*(\d+)"
    r"|(?i)\bs\d+e(\d+)"
    r"|(?i)\bE(\d+)\b"
)

def _extract_episode_number(text: str) -> int | None:
    if not text:
        return None
    m = _EP_NUM_PAT.search(text)
    if m:
        for g in m.groups():
            if g:
                try:
                    n = int(g)
                    return n if n > 0 else None
                except Exception:
                    pass
    # Fallback: first number after "episode|ep|e"
    m2 = re.search(r"(?i)\b(?:episode|ep|e)\b.*?\b(\d{1,3})\b", text or "")
    if m2:
        try:
            n = int(m2.group(1))
            return n if n > 0 else None
        except Exception:
            pass
    return None

# -------------------------------------------------------------------
# Local FAQ (unified) for simple Q&A in three languages
# -------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
FAQ_PATH = os.path.join(DATA_DIR, "faq_unified.json")

def _normalize(text: str) -> str:
    t = (text or "").strip().lower()
    t = re.sub(r"[!?.,;:]+$", "", t)
    return t



# Shared small-talk intents (not Movie/TV facts)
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
            "en": (
                "Hello! I’m a tri-lingual Movie/TV chatbot (English • Sinhala • Tamil).\n"
                "I can do small talk (hi/thanks/bye) and answer mmovie/tv series questions:\n"
                "• Movie details: Directors, cast, genres, runtime, release dates, ratings, awards, studios\n"
                "• TV details: seasons, total episodes, and episode queries like “episode 3 summary/name”\n"
                "• Works with Sinhala/Tamil scripts or Latin transliteration\n"
                "Try: “Who directed Inception?”, “Breaking Bad episodes”, “Chernobyl episode 2 summary”."
            ),
            "si": (
                "හෙලෝ! මම ඉංග්‍රීසි • සිංහල • දෙමළ භාෂා ත්‍රිභාෂා Movie/TV චැට්බොට් එක.\n"
                "මට සරල කතාබහ සහ චිත්‍රපට/ටීවී කතා ගැන විස්තර දීමට හැකිය:\n"
                "• චිත්‍රපට : අධ්‍යක්ෂණය, නළුවන්/නිළියෝ, වර්ග, කාලය, නිකුත් දිනය, ඇගයීම්, සම්මාන, ස්ටූඩියෝ\n"
                "• ටීවී: කාලවල, සමස්ත කථාංග, සහ “episode 3 summary/name” වැනි කථාංග විස්තර\n"
                "• සිංහල/දෙමළ අකුරු හෝ Latin අකුරු (transliteration) සමඟ වැඩ කරයි\n"
                "උදාහරණ: “Inception අධ්‍යක්ෂණය කවුද?”, “Breaking Bad episodes”, “Chernobyl episode 2 summary” "
            ),
            "ta": (
                "வணக்கம்! நான் ஆங்கிலம் • සිංහල • தமிழ் மொழிகளில் பேசும் Movie/TV சாட்பாட்.\n"
                "சிறிய உரையாடல், தற்போதைய நேரம்/தேதி சொல்லுதல், மற்றும் படம்/சீரியல் கேள்விகளுக்கு பதில் அளிப்பேன்:\n"
                "• இயக்குனர், நடிகர்கள், வகை, இயக்கநேரம், வெளியீட்டு தேதி, மதிப்பீடுகள், விருதுகள், ஸ்டுடியோ\n"
                "• டிவி: seasons, மொத்த அத்தியாயங்கள், மற்றும் “episode 3 summary/name” போன்ற அத்தியாய விவரங்கள்\n"
                "• தமிழ்/සිංහල எழுத்துக்கள் அல்லது Latin transliteration உடன் வேலை செய்கிறேன்\n"
                "உதாரணம்: “Who directed Inception?”, “Breaking Bad episodes”, “Chernobyl episode 2 summary”, “what time is it now”."
            )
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
            "si": ["ස්තුතියි", "ඔබට ස්තුතියි", "istuti", "istutiyi"],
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

def _match_from_list(text: str, patterns: list[str]) -> bool:
    t = _normalize(text)

    # 1) exact match first (most strict)
    for p in patterns:
        if _normalize(p) == t:
            return True

    # 2) fallback: whole-word / bounded match (no substring-in-the-middle)
    #    Uses ASCII-ish notion of "word char" which is fine for EN small-talk keys.
    import re
    for p in patterns:
        np = _normalize(p)
        # match only if np appears as a whole token (e.g., " hi ", start/end, or punctuation-bounded)
        if re.search(rf'(?<!\w){re.escape(np)}(?!\w)', t):
            return True

    return False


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

# -------------------------------------------------------------------
# TV-first resolver for TV-specific intents
# -------------------------------------------------------------------
_TV_ONLY_INTENTS = {
    "ask_episode_name",
    "ask_episode_summary",
    "ask_episode_count",
    "ask_episodes",
    "ask_seasons",
    "ask_created_by",  # optional but OK to prefer TV
}

def _resolve_title_tv_first(user_text: str, lang_priority: List[str]) -> Optional[str]:
    """
    Try to resolve a title by checking TV entries first (titles + aliases), in the given lang priority.
    Falls back to None if nothing matches (caller will then try the generic resolve_title()).
    """
    kb = load_kb()
    # Build list of tuples (id, lang, title_or_alias) for TV only
    tv_rows: List[tuple[str, str, str]] = []
    for item in kb.get("tv", []):
        _id = item.get("id")
        for lang, key in (("en","title_en"), ("si","title_si"), ("ta","title_ta")):
            t = item.get(key)
            if _id and t:
                tv_rows.append((_id, lang, t))
        for lang, key in (("en","aliases_en"), ("si","aliases_si"), ("ta","aliases_ta")):
            aliases = item.get(key) or []
            for a in aliases:
                tv_rows.append((_id, lang, a))

    q = normalize_title(user_text or "")
    # check in lang priority order
    for lg in lang_priority:
        for _id, row_lang, name in tv_rows:
            if row_lang != lg or not name:
                continue
            if normalize_title(name) in q:
                return _id
    # final: try any lang (substring)
    for _id, _row_lang, name in tv_rows:
        if name and normalize_title(name) in q:
            return _id
    return None

# -------------------------------------------------------------------
# Movie/TV chatbot entry
# -------------------------------------------------------------------
FALLBACK = {
    "en": "I couldn’t figure that out. Try asking like: “Who directed <title>?” or “<title> summary”.",
    "si": "එය හදුනාගත නොහැකි විය. “<ශීර්ෂය> අධ්‍යක්ෂණය කවුද?” නැතහොත් “<ශීර්ෂය> කතාව” ලෙස අහන්න.",
    "ta": "அதை புரிந்துகொள்ள முடியவில்லை. “<தலைப்பு> இயக்குனர் யார்?” அல்லது “<தலைப்பு> கதை” என்று கேளுங்கள்."
}

# --- helpers to check record kind by id ---
def _is_tv_id(entity_id: str) -> bool:
    kb = load_kb()
    return any(item.get("id") == entity_id for item in kb.get("tv", []))

def _is_movie_id(entity_id: str) -> bool:
    kb = load_kb()
    return any(item.get("id") == entity_id for item in kb.get("movies", []))

def reply_movie_tv(message: str, last_lang: str | None = None) -> tuple[str, str | None]:
    debug_log("RAW MESSAGE:", message)

    # 1) detect language (still useful for counts, but NOT for final output)
    det = detect_language(message or "")
    if isinstance(det, dict):
        det["text"] = message or ""
    debug_log("Detected language:", det)

    router_lang = choose_language(det, last_lang=last_lang)  # may be en/si/ta (kept for prioritization)
    debug_log("Router language:", router_lang)

    # 2) Decide FINAL OUTPUT language per message (strict rule)
    forced = _script_forced_lang(message)
    if forced:
        answer_lang = forced                      # si or ta
    else:
        answer_lang = "en"                        # no SI/TA script -> English
    debug_log("Answer language:", answer_lang)

    # 3) Intent detection
    if answer_lang == "en":
        intent_priority = ["en", "si", "ta"]
    else:
        intent_priority = [answer_lang, "en", ("ta" if answer_lang == "si" else "si")]

    intent, _pat = None, None
    for lg in intent_priority:
        intent, _pat = detect_intent(message or "", lg)
        if intent:
            matched_lang = lg  # noqa: F841
            break
    debug_log("Detected intent:", intent, "| Matched pattern:", _pat)

    if not intent:
        debug_log("No intent detected — using fallback.")
        return (FALLBACK.get(answer_lang, FALLBACK["en"]), answer_lang)

    # 4) Entity resolution (TV-first if intent is TV-specific)
    if answer_lang == "en":
        resolve_priority = ["en", "si", "ta"]
    else:
        resolve_priority = [answer_lang, "en", ("ta" if answer_lang == "si" else "si")]

    prefer_tv = intent in _TV_ONLY_INTENTS
    entity_id = None
    debug_log("TV-only intent?", prefer_tv)

    # try TV-first if TV-only intent
    if prefer_tv:
        entity_id = _resolve_title_tv_first(message or "", resolve_priority)
        debug_log("TV-first resolver entity_id:", entity_id)

    # fall back to generic resolver if still None
    if not entity_id:
        for lg in resolve_priority:
            entity_id = resolve_title(message or "", lg)
            if entity_id:
                break
    debug_log("Final resolved entity_id:", entity_id)

    # If still not found -> ask for title
    if not entity_id:
        debug_log("Entity not found — asking for title hint.")
        hints = {
            "en": "Which title? Example: “Who directed Inception?”",
            "si": "කොයි ශීර්ෂය ද? උදා: “Inception අධ්‍යක්ෂණය කවුද?”",
            "ta": "எந்த தலைப்பு? உதாரணம்: “Inception இயக்குனர் யார்?”"
        }
        return (hints.get(answer_lang, hints["en"]), answer_lang)

    # If TV-only intent but we somehow resolved to a movie, try one more time to force TV
    if prefer_tv and _is_movie_id(entity_id):
        retry_tv = _resolve_title_tv_first(message or "", resolve_priority)
        if retry_tv:
            debug_log("Resolved movie first — switched to TV entity:", retry_tv)
            entity_id = retry_tv

    # 5) Compose answer in the FINAL answer_lang
    episode_num = None
    if intent in {"ask_episode_name", "ask_episode_summary"}:
        episode_num = _extract_episode_number(message or "")
    debug_log("Extracted episode number:", episode_num)

    debug_log(f"Calling compose_answer(intent={intent}, entity_id={entity_id}, lang={answer_lang}, episode={episode_num})")
    answer = compose_answer(intent, entity_id, answer_lang, episode=episode_num)
    debug_log("compose_answer() result:", answer[:200])

    return (answer, answer_lang)





def reply_chatbot(message: str, last_lang: str | None = None) -> tuple[str, str | None]:
    det = detect_language(message or "")
    if isinstance(det, dict):
        det["text"] = message or ""

    forced = _script_forced_lang(message)
    answer_lang = forced if forced else "en"

    # 0) If it's clearly a small-talk exact/word-bounded hit, answer now.
    if _match_faq(message or "", answer_lang):
        return _match_faq(message or "", answer_lang), answer_lang
    st_intent = _match_intent(message or "", answer_lang)
    if st_intent:
        return _respond_intent(st_intent, answer_lang), answer_lang

    # 1) Try movie/TV pipeline
    ans, lang = reply_movie_tv(message, last_lang=last_lang)

    # 2) If movie/TV failed and returned only the movie-hint fallback,
    #    give the small-talk fallback instead (nicer UX).
    MOVIE_HINTS = {
        "en": "I couldn’t figure that out.",
        "si": "එය හදුනාගත නොහැකි විය.",
        "ta": "அதை புரிந்துகொள்ள முடியவில்லை."
    }
    if ans.startswith(MOVIE_HINTS.get(answer_lang, MOVIE_HINTS["en"])):
        # try generic small-talk fallback reply (uses unified small-talk handler)
        from core.unibot import reply as smalltalk_reply
        return smalltalk_reply(message or "", answer_lang), answer_lang

    return ans, lang


