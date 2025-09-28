# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import List, Tuple, Optional
import os, re

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
SI_FILE = os.path.join(DATA_DIR, "translit_si.txt")
TA_FILE = os.path.join(DATA_DIR, "translit_ta.txt")

_WORD_RE = re.compile(r"[a-zA-Z]+", re.UNICODE)

def _load_list(path: str) -> List[str]:
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f:
        items = [ln.strip().lower() for ln in f if ln.strip()]
    return items

# load once
SI_LEX = set(_load_list(SI_FILE))
TA_LEX = set(_load_list(TA_FILE))

# very small heuristic patterns (expand later)
SI_PATTERNS = [
    r"kohom(a|ada)", r"hond(a|ai)", r"\boya\b", r"\bmata\b", r"\bmage\b",
    r"ayubowan", r"sub(h)?a", r"lassana"
]
TA_PATTERNS = [
    r"vanakkam", r"nandri", r"e(pp|p)d(i|y)", r"illai", r"\bseri\b",
    r"\bungen?al?\b", r"\ben(a|nna)\b", r"romba", r"nalla"
]

_SI_PAT = [re.compile(p) for p in SI_PATTERNS]
_TA_PAT = [re.compile(p) for p in TA_PATTERNS]

def _latin_only(text: str) -> bool:
    # if we find any non-ascii letter, treat as not latin-only
    for ch in text:
        if not (('a' <= ch <= 'z') or ('A' <= ch <= 'Z') or ch.isspace()):
            return False
    return True

def _score(text: str, lex: set, pats: List[re.Pattern]) -> int:
    t = text.lower()
    tokens = _WORD_RE.findall(t)
    score = 0
    # lexicon exact token hits
    for tok in tokens:
        if tok in lex:
            score += 3
    # substring/pattern hits
    for pat in pats:
        if pat.search(t):
            score += 2
    return score

def guess_transliterated_lang(text: str) -> Optional[str]:
    """
    Returns 'si' or 'ta' if likely transliterated Sinhala/Tamil in Latin script;
    else None.
    """
    if not text or not text.strip():
        return None
    if not _latin_only(text):
        return None

    si_score = _score(text, SI_LEX, _SI_PAT)
    ta_score = _score(text, TA_LEX, _TA_PAT)

    # tiny tie-break: prefer the one with strictly larger score
    if si_score == 0 and ta_score == 0:
        return None
    if si_score > ta_score:
        return "si"
    if ta_score > si_score:
        return "ta"
    # tie -> None (ambiguous)
    return None
