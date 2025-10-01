# -*- coding: utf-8 -*-
"""
Answer composition for Movie/TV intents.

Public API:
    compose_answer(intent: str, entity_id: str, lang: str) -> str
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple

from .lml import (
    load_kb, load_glossary, load_translit_maps, load_cache, save_cache,
    get_labels, compose_movie_fact_block,
    translate_text_with_protection,
    protect_entities, unprotect_entities, transliterate_slots
)


# ---------------------------
# Utilities
# ---------------------------
def _pick_people(rec, base_field, lang):
    if lang == "si" and rec.get(f"{base_field}_si"):
        return rec[f"{base_field}_si"]
    if lang == "ta" and rec.get(f"{base_field}_ta"):
        return rec[f"{base_field}_ta"]
    return rec.get(base_field) or []

def _pick_genres(rec, lang):
    if lang == "si" and rec.get("genres_si"):
        return rec["genres_si"]
    if lang == "ta" and rec.get("genres_ta"):
        return rec["genres_ta"]
    return rec.get("genres") or []

def _pick_release_date(rec, lang):
    if lang == "si" and rec.get("release_date_si"):
        return rec["release_date_si"]
    if lang == "ta" and rec.get("release_date_ta"):
        return rec["release_date_ta"]
    return rec.get("release_date")

def _pick_runtime_text(rec, lang):
    if lang == "si" and rec.get("runtime_min_si_text"):
        return rec["runtime_min_si_text"]
    if lang == "ta" and rec.get("runtime_min_ta_text"):
        return rec["runtime_min_ta_text"]
    # fallback to numeric minutes
    m = rec.get("runtime_min")
    return None if m is None else f"{m} min"



def _get_record_by_id(kb: Dict[str, Any], entity_id: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Return (record, kind) where kind in {"movie","tv"} or (None, None) if not found.
    """
    for kind in ("movies", "tv"):
        for item in kb.get(kind, []):
            if item.get("id") == entity_id:
                return item, ("movie" if kind == "movies" else "tv")
    return None, None


def _localized_na(lang: str) -> str:
    msgs = {
        "en": "Sorry — I don't have that information yet.",
        "si": "සමාවන්න — ඒ තොරතුරු මේවන විට නොමැත.",
        "ta": "மன்னிக்கவும் — அந்தத் தகவல் இப்போது இல்லை."
    }
    return msgs.get(lang, msgs["en"])


def _apply_entity_transliteration(text: str, src_lang: str, tgt_lang: str) -> str:
    """
    For structured lines that already use localized labels but contain English names/titles,
    transliterate ONLY the protected entities (titles/people) from src->tgt.
    """
    if not text or src_lang == tgt_lang:
        return text

    glossary = load_glossary()
    maps = load_translit_maps()

    prot, slots = protect_entities(text, glossary)
    slots_tr = transliterate_slots(slots, src_lang, tgt_lang, maps, use_heuristic=True)
    return unprotect_entities(prot, slots_tr)


def _format_list_str(items: List[str]) -> str:
    return ", ".join(items)


# ---------------------------
# Summary helpers
# ---------------------------

def _pick_summary_field(rec: Dict[str, Any], lang: str, long: bool) -> Tuple[Optional[str], str]:
    """
    Returns (text, field_name) for the best available summary field for the requested lang.
    Field name is used for caching key if translation-on-read is needed.
    """
    if long:
        fld = f"summary_{lang}_long"
        if rec.get(fld):
            return rec.get(fld), fld
        # fallback to short if long missing in same lang
        fld_short = f"summary_{lang}_short"
        if rec.get(fld_short):
            return rec.get(fld_short), fld_short
        # fallback to EN long then EN short
        if rec.get("summary_en_long"):
            return rec.get("summary_en_long"), "summary_en_long"
        if rec.get("summary_en_short"):
            return rec.get("summary_en_short"), "summary_en_short"
        return None, "summary"
    else:
        fld = f"summary_{lang}_short"
        if rec.get(fld):
            return rec.get(fld), fld
        # fallback to EN short then EN long
        if rec.get("summary_en_short"):
            return rec.get("summary_en_short"), "summary_en_short"
        if rec.get("summary_en_long"):
            return rec.get("summary_en_long"), "summary_en_long"
        return None, "summary"


def _compose_summary(rec: Dict[str, Any], lang: str, long: bool) -> str:
    """
    Prefer localized summary in target language.
    If missing, translate-on-read from EN with protection (cached).
    """
    text, field_name = _pick_summary_field(rec, lang, long)
    if not text:
        return _localized_na(lang)

    # If the chosen field is already in target lang, return it as-is
    if field_name.endswith(f"_{lang}_short") or field_name.endswith(f"_{lang}_long"):
        return text

    # Else translate-on-read (EN -> lang) with glossary protection + transliteration; cache result
    glossary = load_glossary()
    maps = load_translit_maps()
    cache = load_cache()

    out = translate_text_with_protection(
        text=text,
        src_lang="en",
        tgt_lang=lang,
        glossary=glossary,
        translit_maps=maps,
        cache=cache,
        entity_id=rec.get("id", ""),
        field=field_name
    )
    # persist cache
    save_cache(cache)
    return out


# ---------------------------
# Intent handlers (movie)
# ---------------------------

def _answer_movie(rec: Dict[str, Any], intent: str, lang: str) -> str:
    labels = get_labels()

    if intent == "ask_summary":
        return _compose_summary(rec, lang, long=False)

    if intent == "ask_director":
        directors = _pick_people(rec, "director", lang)   # uses director_si/ta if present
        if not directors:
            return _localized_na(lang)
        return f"{labels['DIRECTED_BY'][lang]}: {_format_list_str(directors)}."

    if intent == "ask_cast":
        cast = rec.get("cast") or []
        if not cast:
            return _localized_na(lang)
        from .lml import format_cast_line
        return format_cast_line(cast, labels, lang)  # roles localize via role_si/role_ta

    if intent == "ask_genre":
        g = _pick_genres(rec, lang)  # <- prefer genres_si/genres_ta
        if not g:
            return _localized_na(lang)
        return f"{labels['GENRE'][lang]}: {', '.join(g)}."

    if intent == "ask_runtime":
        rt_text = _pick_runtime_text(rec, lang)  # <- prefer runtime_min_*_text
        if not rt_text:
            return _localized_na(lang)
        return f"{labels['RUNTIME'][lang]}: {rt_text}."

    if intent == "ask_release_date":
        rd = _pick_release_date(rec, lang)  # <- prefer release_date_si/ta
        if not rd:
            return _localized_na(lang)
        return f"{labels['RELEASE_DATE'][lang]}: {rd}."

    if intent == "ask_ratings":
        from .lml import format_ratings_line
        line = format_ratings_line(rec.get("ratings") or {}, labels, lang)  # uses labels_si/ta if present
        return line or _localized_na(lang)

    if intent == "ask_awards":
        if lang == "si" and rec.get("awards_si"):
            aw = rec["awards_si"]
        elif lang == "ta" and rec.get("awards_ta"):
            aw = rec["awards_ta"]
        else:
            aw = rec.get("awards") or []
        if not aw:
            return _localized_na(lang)
        return f"{labels['AWARDS'][lang]}: {', '.join(aw)}."

    if intent == "ask_production":
        prod = rec.get("production") or {}
        if lang == "si" and prod.get("studio_si"):
            studio = prod["studio_si"]
        elif lang == "ta" and prod.get("studio_ta"):
            studio = prod["studio_ta"]
        else:
            studio = prod.get("studio")
        if not studio:
            return _localized_na(lang)
        return f"{labels['STUDIO'][lang]}: {studio}."

    # Fallback: compact info block
    return compose_movie_fact_block(rec, lang)




# ---------------------------
# Intent handlers (tv)
# ---------------------------

def _sum_episodes(rec: Dict[str, Any]) -> int:
    total = 0
    for s in rec.get("seasons") or []:
        for _ in s.get("episodes") or []:
            total += 1
    return total

def _answer_tv(rec: Dict[str, Any], intent: str, lang: str) -> str:
    labels = get_labels()

    if intent == "ask_summary":
        return _compose_summary(rec, lang, long=False)

    if intent == "ask_director":
        # For TV, some KBs may store "created_by". If absent, we can't answer reliably.
        creators = rec.get("created_by") or []
        if creators:
            line = f"{labels['CREATED_BY'][lang]}: {_format_list_str(creators)}."
            return _apply_entity_transliteration(line, "en", lang)
        return _localized_na(lang)

    if intent == "ask_cast":
        # If you add cast to TV entries later, handle same as movies. For now, not available.
        cast = rec.get("cast") or []
        if cast:
            from .lml import format_cast_line
            return _apply_entity_transliteration(format_cast_line(cast, labels, lang), "en", lang)
        return _localized_na(lang)

    if intent == "ask_genre":
        genres = rec.get("genres") or []
        if not genres:
            return _localized_na(lang)
        from .lml import format_genre_line
        return format_genre_line(genres, labels, lang)

    if intent == "ask_runtime":
        # TV runtime varies per episode; not stored in current KB.
        return _localized_na(lang)

    if intent == "ask_release_date":
        ys = rec.get("year_start")
        ye = rec.get("year_end")
        if ys:
            if ye:
                return f"{labels['RELEASE_DATE'][lang]}: {ys}–{ye}."
            return f"{labels['RELEASE_DATE'][lang]}: {ys}."
        return _localized_na(lang)

    if intent == "ask_ratings":
        from .lml import format_ratings_line
        line = format_ratings_line(rec.get("ratings") or {}, labels, lang)
        return line or _localized_na(lang)

    if intent == "ask_awards":
        from .lml import format_awards_line
        line = format_awards_line(rec.get("awards") or [], labels, lang)
        return line or _localized_na(lang)

    if intent == "ask_production":
        prod = rec.get("production") or {}
        studio = prod.get("studio")
        if studio:
            return f"{labels['STUDIO'][lang]}: {studio}."
        return _localized_na(lang)

    if intent == "ask_seasons":
        seasons = rec.get("seasons") or []
        return f"{labels['SEASONS'][lang]}: {len(seasons)}."

    if intent == "ask_episodes":
        return f"{labels['EPISODES'][lang]}: {_sum_episodes(rec)}."

    # Generic fallback: produce a brief fact block (reuse movie composer where useful fields overlap)
    # For now, just summary + years + genre
    parts: List[str] = []
    parts.append(_compose_summary(rec, lang, long=False))
    ys = rec.get("year_start"); ye = rec.get("year_end")
    if ys:
        if ye:
            parts.append(f"{labels['RELEASE_DATE'][lang]}: {ys}–{ye}.")
        else:
            parts.append(f"{labels['RELEASE_DATE'][lang]}: {ys}.")
    if rec.get("genres"):
        from .lml import format_genre_line
        parts.append(format_genre_line(rec["genres"], labels, lang))
    return "\n".join([p for p in parts if p])


# ---------------------------
# Public API
# ---------------------------

def compose_answer(intent: str, entity_id: str, lang: str) -> str:
    """
    High-level entry: compose an answer string in the requested language.
    Handles both movies and TV entries based on the KB record.
    """
    kb = load_kb()
    rec, kind = _get_record_by_id(kb, entity_id)
    if not rec or not kind:
        return _localized_na(lang)

    if intent in {
        "ask_summary","ask_director","ask_cast","ask_genre","ask_runtime",
        "ask_release_date","ask_ratings","ask_awards","ask_production"
    }:
        if kind == "movie":
            return _answer_movie(rec, intent, lang)
        else:
            return _answer_tv(rec, intent, lang)

    if intent in {"ask_seasons", "ask_episodes"}:
        if kind == "tv":
            return _answer_tv(rec, intent, lang)
        else:
            # Not applicable for movies
            return _localized_na(lang)

    # Unknown intent -> provide a compact facts block / summary as a fallback
    if kind == "movie":
        return compose_movie_fact_block(rec, lang)
    else:
        # minimal TV fallback
        return _answer_tv(rec, "ask_summary", lang)
