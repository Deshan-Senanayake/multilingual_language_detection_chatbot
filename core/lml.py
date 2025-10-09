import os
import json
import regex as re

# Always resolve relative to project root
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # one level up from /core
DATA_DIR = os.path.join(BASE_DIR, "data")

def _load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _save_json(path: str, data: dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_kb():
    """
    Load and merge movies and TV series from separate JSON files.
    Returns combined structure: {"movies": [...], "tv": [...]}
    """
    movies_kb = _load_json(os.path.join(DATA_DIR, "movies_kb.json"))
    tvseries_kb = _load_json(os.path.join(DATA_DIR, "tvseries_kb.json"))
    
    return {
        "movies": movies_kb.get("movies", []),
        "tv": tvseries_kb.get("tv", [])
    }

def load_glossary():
    return _load_json(os.path.join(DATA_DIR, "glossary.json"))

def load_translit_maps():
    return _load_json(os.path.join(DATA_DIR, "translit_maps.json"))

def load_cache():
    return _load_json(os.path.join(DATA_DIR, "translate_cache.json"))

def save_cache(cache: dict):
    _save_json(os.path.join(DATA_DIR, "translate_cache.json"), cache)

    # Remove zero-width characters that sneak in with copied text
_ZW_RE = re.compile(r"[\u200B-\u200D\uFEFF]")

def strip_zero_width(text: str) -> str:
    if not text:
        return ""
    return _ZW_RE.sub("", text)

# Convert fancy punctuation to simple ASCII; collapse whitespace; lowercase (for matching)
# NOTE: Do NOT use this when you want to *display* text. Use it only for matching.
_PUNCT_MAP = str.maketrans({
    "“": '"', "”": '"', "„": '"', "‟": '"', "’": "'", "‘": "'",
    "–": "-", "—": "-", "…": "...", "•": "-",
})

_SPACES_RE = re.compile(r"\s+", flags=re.UNICODE)

def normalize_for_match(text: str) -> str:
    if not text:
        return ""
    t = strip_zero_width(text)
    t = t.translate(_PUNCT_MAP)
    t = t.strip().lower()
    t = _SPACES_RE.sub(" ", t)
    return t

# Tokenize simply for fuzzy matching (letters/digits/marks join)
_WORD_RE = re.compile(r"\p{L}[\p{L}\p{Mn}\p{Nd}\p{Pc}\p{Join_Control}]*", re.UNICODE)

def simple_tokenize(text: str):
    if not text:
        return []
    return _WORD_RE.findall(strip_zero_width(text))

# Title-specific normalization (keeps important ASCII punctuation, but ready for fuzzy)
def normalize_title(text: str) -> str:
    # For titles, we don't lowercase for display—but for matching, we will.
    return normalize_for_match(text)

# ---------- Glossary protection ----------

def gather_protected_terms(glossary: dict) -> list[str]:
    """
    Collect protected terms from glossary:
      - glossary["protected_terms"] (list of canonical names/titles)
      - glossary["aliases"] values (lists)
    Return a de-duplicated list sorted by length (desc) to match longer terms first.
    """
    terms = []
    if glossary and isinstance(glossary, dict):
        terms.extend(glossary.get("protected_terms", []))
        aliases = glossary.get("aliases", {})
        for k, vals in (aliases.items() if isinstance(aliases, dict) else []):
            if k: terms.append(k)
            if isinstance(vals, list):
                terms.extend([v for v in vals if v])
    # De-dup while preserving order preference: longest first to avoid partial overlaps
    uniq = list(dict.fromkeys(terms))  # preserve first occurrence order
    uniq.sort(key=lambda s: len(s or ""), reverse=True)
    return uniq


def build_protection_regex(terms: list[str]):
    """
    Build a single regex that matches any of the protected terms.
    - We normalize spacing and punctuation lightly for robust matching.
    - We do NOT lowercase the source text globally; we use (?i) for ASCII-insensitive where safe.
    """
    if not terms:
        return None

    # Escape regex meta, but allow Unicode letters as-is
    escaped = []
    for t in terms:
        if not t:
            continue
        # Normalize zero-width & trim spaces inside the term itself for stability
        tt = strip_zero_width(t).strip()
        if not tt:
            continue
        escaped.append(re.escape(tt))

    # Join into one big alt group; (?u) for unicode; (?i) for case-insensitive (safe for ASCII names)
    # Note: Sinhala/Tamil have no case; (?i) mainly helps English aliases.
    pattern = r"(?iu)(" + "|".join(escaped) + r")"
    try:
        return re.compile(pattern)
    except Exception:
        # fallback: if the pattern becomes too big, split—but with our small KB it should be fine
        return re.compile(r"(?iu)(" + "|".join(escaped[:128]) + r")")


def protect_entities(text: str, glossary: dict):
    """
    Replace protected names/titles with markers like «NE0», «NE1», ...
    Returns (protected_text, slots) where slots is a list of originals.
    """
    if not text:
        return "", []

    terms = gather_protected_terms(glossary)
    rx = build_protection_regex(terms)
    if not rx:
        return text, []

    slots: list[str] = []
    idx = 0

    def _sub(m):
        nonlocal idx
        original = m.group(0)
        slots.append(original)
        marker = f"«NE{idx}»"
        idx += 1
        return marker

    protected = rx.sub(_sub, text)
    return protected, slots


def unprotect_entities(text: str, slots: list[str]):
    """
    Restore markers back to original strings.
    """
    if not text or not slots:
        return text

    # Replace «NEk» back in order
    for i, val in enumerate(slots):
        text = text.replace(f"«NE{i}»", val)
    return text


# ---------- Transliteration lookups ----------

def normalize_key_for_maps(s: str) -> str:
    """
    Normalize a term for robust dictionary lookups:
    - strip zero-width chars
    - collapse spaces
    - keep case as-is for display but use lowercase for key
    """
    if not s:
        return ""
    k = strip_zero_width(s).strip()
    k = _SPACES_RE.sub(" ", k)
    return k.lower()


def get_map(maps: dict, src_lang: str, tgt_lang: str) -> dict:
    """
    Return the appropriate map (e.g., en_to_si) from translit_maps.json.
    If missing, returns empty dict.
    """
    if not maps or not isinstance(maps, dict):
        return {}
    key = f"{src_lang}_to_{tgt_lang}"
    return maps.get(key, {}) if isinstance(maps.get(key, {}), dict) else {}


def translit_lookup(term: str, src_lang: str, tgt_lang: str, maps: dict) -> str | None:
    """
    Try transliteration by dictionary lookup:
    1) exact key
    2) normalized key (lowercased)
    If found, return mapped string; otherwise None.
    """
    table = get_map(maps, src_lang, tgt_lang)
    if not table:
        return None

    # direct match
    if term in table:
        return table[term]

    # normalized match
    norm_table = {normalize_key_for_maps(k): v for k, v in table.items()}
    k = normalize_key_for_maps(term)
    if k in norm_table:
        return norm_table[k]

    return None


# Optional heuristic hook: for unknown names/titles
def _heuristic_transliterate(term: str, src_lang: str, tgt_lang: str) -> str | None:
    """
    Minimal placeholder heuristic.
    For now:
      - If src is 'ta' or 'si' and tgt is 'en': return term unchanged (names often kept in Latin in KB).
      - If src is 'en' and tgt in {'si','ta'}: return term unchanged (better than wrong guess).
    You can later plug a real rule-based romanizer or a model here.
    """
    # TODO: implement real heuristics / model later
    return None


def transliterate_term(term: str, src_lang: str, tgt_lang: str, maps: dict, use_heuristic: bool = True) -> str:
    """
    Map-first transliteration for entity terms (names/titles).
    Falls back to a minimal heuristic (currently no-op) if not found.
    Always returns a string (original term if nothing else).
    """
    if not term or src_lang == tgt_lang:
        return term

    mapped = translit_lookup(term, src_lang, tgt_lang, maps)
    if mapped:
        return mapped

    if use_heuristic:
        guess = _heuristic_transliterate(term, src_lang, tgt_lang)
        if guess:
            return guess

    return term  # safe fallback


def transliterate_slots(slots: list[str], src_lang: str, tgt_lang: str, maps: dict, use_heuristic: bool = True) -> list[str]:
    """
    Transliterate a list of protected entity strings (e.g., names/titles) in order.
    Returns a *new* list, does not mutate input.
    """
    out = []
    for s in slots or []:
        out.append(transliterate_term(s, src_lang, tgt_lang, maps, use_heuristic=use_heuristic))
    return out


# ---------- Translation & Caching ----------

import hashlib
from typing import Optional, Dict, Any, List, Tuple

def _hash_text(txt: str) -> str:
    return hashlib.sha1((txt or "").encode("utf-8")).hexdigest()[:16]

def cache_get(cache: dict, key: str) -> Optional[str]:
    if not isinstance(cache, dict):
        return None
    return cache.get(key)

def cache_put(cache: dict, key: str, value: str) -> None:
    cache[key] = value

def make_cache_key(entity_id: str, field: str, src_lang: str, tgt_lang: str, text: str) -> str:
    return f"{entity_id or 'NA'}::{field or 'NA'}::{src_lang}->{tgt_lang}::{_hash_text(text)}"

def translate_text_freeform_stub(text: str, src_lang: str, tgt_lang: str) -> str:
    """
    Placeholder MT: returns the original text.
    Later you can plug a real MT here.
    """
    return text

def translate_text_with_protection(
        text: str,
        src_lang: str,
        tgt_lang: str,
        glossary: dict,
        translit_maps: dict,
        cache: dict,
        *,
        entity_id: str,
        field: str
) -> str:
    """
    Translate free text (e.g., summaries) with:
      1) protect_entities
      2) MT stub
      3) transliterate protected slots from src->tgt
      4) unprotect
      5) cache
    """
    if not text or src_lang == tgt_lang:
        return text or ""

    # Cache
    key = make_cache_key(entity_id, field, src_lang, tgt_lang, text)
    hit = cache_get(cache, key)
    if hit is not None:
        return hit

    # Protect -> MT -> Transliterate entities -> Unprotect
    prot, slots = protect_entities(text, glossary)
    mt = translate_text_freeform_stub(prot, src_lang, tgt_lang)
    slots_tr = transliterate_slots(slots, src_lang, tgt_lang, translit_maps, use_heuristic=True)
    out = unprotect_entities(mt, slots_tr)

    cache_put(cache, key, out)
    return out

# ---------- Structured (template-based) localization ----------

def join_names(names: List[str], lang: str) -> str:
    """
    Simple joiner; adjust if you want language-specific punctuation.
    """
    sep = ", "  # could be " • " for some langs if you prefer
    return sep.join(names)

def format_director_line(director_list: List[str], labels: Dict[str, Dict[str, str]], lang: str) -> str:
    label = labels["DIRECTED_BY"][lang]
    return f"{label}: {join_names(director_list, lang)}."

def format_cast_line(cast_list, labels, lang):
    label = labels["CAST"][lang]
    items = []
    for c in cast_list[:10]:
        nm = c.get("name", "")
        role = c.get("role")
        if lang == "si" and c.get("role_si"): role = c["role_si"]
        elif lang == "ta" and c.get("role_ta"): role = c["role_ta"]
        items.append(f"{nm} ({role})" if role else nm)
    return f"{label}: {join_names(items, lang)}."


def format_genre_line(genres, labels, lang):
    # NEW: prefer localized genres if present
    if lang == "si":
        local = genres
        try:
            # if caller passes the whole record, adjust accordingly, but here we assume list
            pass
        except Exception:
            pass
    label = labels["GENRE"][lang]
    # Expect caller to pass record OR list; handle both
    if isinstance(genres, dict):
        g = genres.get("genres_si") if lang == "si" else genres.get("genres_ta") if lang == "ta" else genres.get("genres")
    else:
        # If we only have the list (current usage), then we cannot see the localized list here.
        # Instead, let’s add a tiny helper below and use it from answers.py.
        g = genres
    return f"{label}: {join_names(g or [], lang)}."

def pick_genres(rec: dict, lang: str):
    if lang == "si" and rec.get("genres_si"):
        return rec["genres_si"]
    if lang == "ta" and rec.get("genres_ta"):
        return rec["genres_ta"]
    return rec.get("genres", [])


def format_runtime_line(minutes, labels, lang):
    # Prefer fully localized text if provided in KB
    if lang == "si" and isinstance(minutes, dict):
        # not used this way; we'll handle in answers.py
        pass
    label = labels["RUNTIME"][lang]
    # If caller gives us the record, we could look up *_text; but the current signature passes int.
    # We'll handle localized runtime in answers.py and call this only as fallback.
    if minutes is None:
        return None
    return f"{label}: {minutes} min."


def format_release_line(date_iso, labels, lang):
    if not date_iso:
        return None
    label = labels["RELEASE_DATE"][lang]
    return f"{label}: {date_iso}."


def format_ratings_line(ratings, labels, lang):
    if not ratings:
        return None
    label = labels["RATINGS"][lang]

    # Prefer localized source labels from the KB
    ls = None
    if lang == "si" and "labels_si" in ratings:
        ls = ratings["labels_si"]
    elif lang == "ta" and "labels_ta" in ratings:
        ls = ratings["labels_ta"]

    # Built-in fallback maps (used if KB labels_* absent)
    if ls is None and lang == "si":
        ls = {
            "imdb": "අයි එම් ඩි බී",
            "rt_tomatometer": "රොට්න් ටොමටෝස්",
            "metacritic": "මෙටාක්‍රිටික්",
        }
    if ls is None and lang == "ta":
        ls = {
            "imdb": "ஐஎம்டிபி",
            "rt_tomatometer": "ராட்டன் டோமேட்டோஸ்",
            "metacritic": "மெட்டாகிரிட்டிக்",
        }

    def src(name_en: str, default_short: str):
        if ls and name_en in ls:
            return ls[name_en]
        return default_short  # fallback to EN short

    parts = []
    if "imdb" in ratings:
        parts.append(f"{src('imdb','IMDb')} {ratings['imdb']}")
    if "rt_tomatometer" in ratings:
        parts.append(f"{src('rt_tomatometer','RT')} {ratings['rt_tomatometer']}%")
    if "metacritic" in ratings:
        parts.append(f"{src('metacritic','MC')} {ratings['metacritic']}")

    if not parts:
        return None
    return f"{label}: {', '.join(parts)}."




def format_awards_line(awards: List[str], labels: Dict[str, Dict[str, str]], lang: str) -> Optional[str]:
    if not awards:
        return None
    label = labels["AWARDS"][lang]
    return f"{label}: {join_names(awards, lang)}."


# ---------- Localization labels (EN • SI • TA) ----------

def get_labels() -> dict:
    """
    Localized UI labels for structured facts. Extend as needed.
    """
    return {
        "DIRECTED_BY": {
            "en": "Directed by",
            "si": "අධ්‍යක්ෂණය",
            "ta": "இயக்கம்"
        },
        "WRITTEN_BY": {
            "en": "Written by",
            "si": "රචනය",
            "ta": "எழுத்து"
        },
        "CAST": {
            "en": "Cast",
            "si": "නළුවන්",
            "ta": "நடிகர்கள்"
        },
        "GENRE": {
            "en": "Genre",
            "si": "වර්ගය",
            "ta": "வகை"
        },
        "RUNTIME": {
            "en": "Runtime",
            "si": "කාලය",
            "ta": "நேரம்"
        },
        "RELEASE_DATE": {
            "en": "Release date",
            "si": "නිකුත් කළ දිනය",
            "ta": "வெளியீட்டு தேதி"
        },
        "RATINGS": {
            "en": "Ratings",
            "si": "ඇගයීම්",
            "ta": "மதிப்பீடுகள்"
        },
        "AWARDS": {
            "en": "Awards",
            "si": "पुरस्कार (Awards)".replace("पुरस्कार","සම්මාන"),  # ensure Sinhala word
            "ta": "விருதுகள்"
        },
        "SEASONS": {
            "en": "Seasons",
            "si": "කාලවල",
            "ta": "பருவங்கள்"
        },

        "EPISODE": {
            "en": "Episode",
            "si": "කථාංගය",
            "ta": "அத்தியாயம்"
        },
        "EPISODES": {
            "en": "Episodes",
            "si": "කථාංග",
            "ta": "அத்தியாயங்கள்"
        },
        "CREATED_BY": {
            "en": "Created by",
            "si": "නිර්මාණය කළේ",
            "ta": "உருவாக்கியவர்"
        },


        "STUDIO": {
            "en": "Studio",
            "si": "ස්ටූඩියෝ",
            "ta": "ஸ்டுடியோ"
        },
        "BUDGET": {
            "en": "Budget",
            "si": "පිරිවැය",
            "ta": "திட்டச் செலவு"
        },
        "BOX_OFFICE": {
            "en": "Box office",
            "si": "කැෂ් අම්මාව (Box office)".replace("කැෂ් අම්මාව (Box office)","ආදායම"),
            "ta": "வசூல்"
        }
    }


def compose_movie_fact_block(movie: dict, lang: str) -> str:
    """
    Build a compact, localized facts block for a movie using label pack + structured formatters.
    """
    labels = get_labels()
    lines = []

    if movie.get("director"):
        lines.append(format_director_line(movie["director"], labels, lang))

    if movie.get("writers"):
        label = labels["WRITTEN_BY"][lang]
        lines.append(f"{label}: {join_names(movie['writers'], lang)}.")

    if movie.get("cast"):
        lines.append(format_cast_line(movie["cast"], labels, lang))

    if movie.get("genres"):
        lines.append(format_genre_line(movie["genres"], labels, lang))

    rt = format_runtime_line(movie.get("runtime_min"), labels, lang)
    if rt: lines.append(rt)

    rl = format_release_line(movie.get("release_date"), labels, lang)
    if rl: lines.append(rl)

    r = format_ratings_line(movie.get("ratings"), labels, lang)
    if r: lines.append(r)

    aw = format_awards_line(movie.get("awards"), labels, lang)
    if aw: lines.append(aw)

    # Optional: production info
    prod = movie.get("production") or {}
    studio = prod.get("studio")
    if studio:
        label = labels["STUDIO"][lang]
        lines.append(f"{label}: {studio}.")

    return "\n".join(lines)
