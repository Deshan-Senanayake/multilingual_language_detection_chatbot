# -*- coding: utf-8 -*-
from typing import Dict, List, Optional
from core.neutral import is_neutral


def choose_language(detect_result: Dict, last_lang: Optional[str] = None) -> str:
    # --- NEW: guard against None / bad shapes ---
    if not isinstance(detect_result, dict):
        return last_lang or "en"

    text = detect_result.get("text")  # may be None; that's fine
    confidence = detect_result.get("confidence", 1.0)
    counts = detect_result.get("counts") or {'si': 0, 'ta': 0, 'en': 0}
    first_lang = detect_result.get("first_lang")
    primary = detect_result.get("primary")
    langs = detect_result.get("languages") or []


    # Case 1: explicit neutral (ok, emoji, ...)
    if text and is_neutral(text):
        return last_lang or "en"

    # Case 2: low confidence (<0.6) -> use memory if possible
    if confidence < 0.6:
        if last_lang:
            return last_lang
        return "en"
    """
    Decide final language using:
    1) Weighted dominance (prefer local scripts over English if mixed)
    2) si vs ta tie-breakers
    3) last_lang memory for ambiguous cases
    """
    primary = detect_result.get('primary')
    langs: List[str] = detect_result.get('languages') or []
    counts = (detect_result.get('counts') or {'si':0,'ta':0,'en':0})
    first_lang = detect_result.get('first_lang')

    # If detector already confident and not mixed, accept it.
    if primary in ('si', 'ta', 'en') and len(langs) == 1:
        return primary

    # Weighted dominance: local scripts get a slight boost
    # (so "Hi ආයුබෝවන්" -> si even if token counts tie)
    w = {'si': 1.4, 'ta': 1.4, 'en': 1.0}
    score = {k: counts.get(k, 0) * w[k] for k in ('si','ta','en')}

    # If any local script present with English, prefer the higher-scoring local
    if (counts['si'] + counts['ta']) > 0:
        # choose max of si/ta; compare with en only if en is clearly larger
        local = 'si' if score['si'] >= score['ta'] else 'ta'
        if score[local] >= score['en'] * 0.9:  # small margin to prefer local
            return local

    # If only si and ta are present, pick the larger; tie -> use memory/first
    if counts['en'] == 0 and (counts['si'] > 0 and counts['ta'] > 0):
        if counts['si'] > counts['ta']:
            return 'si'
        if counts['ta'] > counts['si']:
            return 'ta'
        # tie: prefer last_lang if it's si/ta; else first token's lang; else si
        if last_lang in ('si','ta'):
            return last_lang
        if first_lang in ('si','ta'):
            return first_lang
        return 'si'

    # If only English present (or ambiguous), use last_lang if available
    if counts['en'] > 0 and (counts['si'] == 0 and counts['ta'] == 0):
        if last_lang in ('si','ta','en'):
            return last_lang
        return 'en'

    # Fallbacks
    if primary in ('si','ta','en'):
        return primary
    for l in ('si','ta','en'):
        if l in langs:
            return l
    return last_lang or 'en'
