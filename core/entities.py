# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Dict, List, Optional, Tuple
from difflib import get_close_matches

from .lml import (
    load_kb, load_translit_maps, normalize_for_match, normalize_title,
    transliterate_term, simple_tokenize
)

def _collect_titles(kb: Dict) -> List[Tuple[str, str, str]]:
    """
    Return list of (id, lang, title) for all titles in KB (movies + tv).
    lang in {'en','si','ta'}
    """
    rows = []
    for section in ("movies", "tv"):
        for item in kb.get(section, []):
            _id = item.get("id")
            for lang, key in (("en","title_en"), ("si","title_si"), ("ta","title_ta")):
                t = item.get(key)
                if t:
                    rows.append((_id, lang, t))
    return rows

def _find_exact(user_q: str, titles: List[Tuple[str,str,str]], user_lang: str) -> Optional[str]:
    q = normalize_title(user_q)
    for _id, lang, t in titles:
        if lang == user_lang and normalize_title(t) == q:
            return _id
    return None

def _find_fuzzy(user_q: str, titles: List[Tuple[str,str,str]], prefer_lang: Optional[str]=None) -> Optional[str]:
    # Build a lookup of norm_title -> id (keep first seen per lang preference)
    norms: List[Tuple[str,str]] = []
    for _id, lang, t in titles:
        norms.append((normalize_title(t), _id))

    candidates = list(set([normalize_title(user_q)] + simple_tokenize(user_q)))
    for cand in candidates:
        matches = get_close_matches(cand, [n for n, _ in norms], n=1, cutoff=0.7)
        if matches:
            best = matches[0]
            # return first id with that norm title
            for n, _id in norms:
                if n == best:
                    return _id
    return None

def resolve_title(user_text: str, user_lang: str) -> Optional[str]:
    """
    Resolve a movie/tv id from user_text in the user's language:
    1) exact in user_lang
    2) transliterate to English and exact in EN
    3) fuzzy across all titles
    """
    kb = load_kb()
    titles = _collect_titles(kb)

    # 1) exact match in user language
    hit = _find_exact(user_text, titles, user_lang)
    if hit:
        return hit

    # 2) transliterate to English and match EN
    maps = load_translit_maps()
    to_en = transliterate_term(user_text, user_lang, "en", maps, use_heuristic=True)
    if to_en and to_en != user_text:
        hit = _find_exact(to_en, titles, "en")
        if hit:
            return hit

    # 3) fuzzy match across all
    return _find_fuzzy(user_text, titles, prefer_lang=user_lang)
