# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Dict, List, Optional, Tuple
from difflib import get_close_matches

from .lml import (
    load_kb, load_translit_maps, normalize_for_match, normalize_title,
    transliterate_term, simple_tokenize
)

import regex as re

_STOPWORDS_EN = {"the", "a", "an"}

def _tokens(text: str):
    # same tokenization style you already use elsewhere
    return set(re.findall(r"\p{L}[\p{L}\p{Mn}\p{Nd}\p{Pc}\p{Join_Control}]*", normalize_title(text)))

def _strip_leading_article(title: str) -> str:
    t = normalize_title(title)
    parts = t.split()
    if parts and parts[0] in _STOPWORDS_EN:
        return " ".join(parts[1:])
    return title

def _find_token_subset(user_q: str, titles: list[tuple[str,str,str]], lang: str, min_hits: int = 2) -> str | None:
    """
    Match if (title tokens - stopwords) ⊆ query tokens, with a minimum token hit.
    Only for EN titles here (since articles logic is EN), but you can extend per language.
    """
    q_tokens = _tokens(user_q)
    if not q_tokens:
        return None

    for _id, t_lang, t in titles:
        if t_lang != lang or not t:
            continue
        cand = _strip_leading_article(t) if lang == "en" else t
        t_tokens = _tokens(cand) - _STOPWORDS_EN
        # require at least min_hits tokens and subset match
        if t_tokens and len(t_tokens & q_tokens) >= min_hits and t_tokens.issubset(q_tokens):
            return _id
    return None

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
    kb = load_kb()
    titles = _collect_titles(kb)

    # 0) substring in the user language
    hit = _find_substring(user_text, titles, user_lang)
    if hit:
        return hit

    # 0.1) substring with leading article stripped (EN only)
    if user_lang == "en":
        stripped = _strip_leading_article(user_text)
        if stripped and stripped != user_text:
            hit = _find_substring(stripped, titles, "en")
            if hit:
                return hit

    # 1) exact match in user language
    hit = _find_exact(user_text, titles, user_lang)
    if hit:
        return hit

    # 1.1) token-subset match in user language (handles "dark knight" vs "the dark knight")
    hit = _find_token_subset(user_text, titles, user_lang, min_hits=2)
    if hit:
        return hit

    # 2) transliterate to English and try substring + exact in EN
    maps = load_translit_maps()
    to_en = transliterate_term(user_text, user_lang, "en", maps, use_heuristic=True)
    if to_en and to_en != user_text:
        hit = _find_substring(to_en, titles, "en")
        if hit:
            return hit
        hit = _find_exact(to_en, titles, "en")
        if hit:
            return hit
        # 2.1) token-subset in EN
        hit = _find_token_subset(to_en, titles, "en", min_hits=2)
        if hit:
            return hit

    # 3) substring across any language
    hit = _find_substring_any_lang(user_text, titles)
    if hit:
        return hit

    # 4) fuzzy across all
    return _find_fuzzy(user_text, titles, prefer_lang=user_lang)


def _find_substring(user_q: str, titles: list[tuple[str,str,str]], lang: str) -> Optional[str]:
    """
    Substring match: if a title in the given lang appears inside the user text.
    Both sides normalized (spacing/punct/lower).
    """
    q = normalize_title(user_q)
    for _id, t_lang, t in titles:
        if t_lang != lang or not t:
            continue
        nt = normalize_title(t)
        if nt and nt in q:
            return _id
    return None

def _find_substring_any_lang(user_q: str, titles: list[tuple[str,str,str]]) -> Optional[str]:
    """
    Substring match across all languages (useful for mixed-script questions).
    """
    q = normalize_title(user_q)
    for _id, _lang, t in titles:
        if not t:
            continue
        nt = normalize_title(t)
        if nt and nt in q:
            return _id
    return None