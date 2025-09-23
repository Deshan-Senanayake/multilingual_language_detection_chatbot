# -*- coding: utf-8 -*-
"""
Language detection via Unicode script analysis + token-level tagging.
Supports Sinhala (si), Tamil (ta), English (en). Also flags mixed cases.
"""

from typing import Dict, List, Tuple
import regex as re

# Unicode blocks (inclusive ranges)
# Sinhala: U+0D80–U+0DFF
# Tamil:   U+0B80–U+0BFF
SINHALA_RANGE = (0x0D80, 0x0DFF)
TAMIL_RANGE   = (0x0B80, 0x0BFF)

WORD_RE = re.compile(r"\p{L}[\p{L}\p{Mn}\p{Nd}\p{Pc}\p{Join_Control}]*", re.UNICODE)

def _script_of_char(ch: str) -> str:
    cp = ord(ch)
    if SINHALA_RANGE[0] <= cp <= SINHALA_RANGE[1]:
        return 'si'
    if TAMIL_RANGE[0] <= cp <= TAMIL_RANGE[1]:
        return 'ta'
    # Treat ASCII letters/digits as 'en' (Latin)
    if ('a' <= ch <= 'z') or ('A' <= ch <= 'Z'):
        return 'en'
    if ch.isdigit():
        return 'en'
    return 'other'


def classify_token(token: str) -> str:
    counts = {'si':0, 'ta':0, 'en':0, 'other':0}
    for ch in token:
        counts[_script_of_char(ch)] += 1
    # Choose the script with highest count
    lang = max(counts, key=counts.get)
    # If all zero (shouldn't happen), fallback to 'other'
    return lang if counts[lang] > 0 else 'other'


def detect_languages(text: str) -> Dict[str, int]:
    counts = {'si':0, 'ta':0, 'en':0}
    for ch in text:
        sc = _script_of_char(ch)
        if sc in counts:
            counts[sc] += 1
    return counts


def detect_language(text: str) -> Dict:
    """
    Returns:
      {
        'primary': 'si'|'ta'|'en'|'mixed'|'unknown',
        'languages': ['si','en', ...],
        'per_token': [(token, 'si'|'ta'|'en'|'other'), ...]
      }
    """
    if not text or not text.strip():
        return {'primary':'unknown','languages':[], 'per_token':[]}

    tokens = WORD_RE.findall(text)
    per_token: List[Tuple[str,str]] = []
    token_counts = {'si':0,'ta':0,'en':0,'other':0}

    for tok in tokens:
        lang = classify_token(tok)
        per_token.append((tok, lang))
        token_counts[lang] += 1

    # Primary by token dominance, prioritizing si/ta if present
    langs_present = [l for l in ['si','ta','en'] if token_counts[l] > 0]
    primary = 'unknown'
    if len(langs_present) == 0 and tokens:
        primary = 'en'  # default when only 'other' detected but there were tokens
    elif len(langs_present) == 1:
        primary = langs_present[0]
    elif len(langs_present) >= 2:
        # Mixed; pick the dominant as primary and mark 'mixed'
        dominant = max(['si','ta','en'], key=lambda l: token_counts[l])
        primary = dominant

    # language list for reporting
    languages = langs_present

    # If multiple present, we can mark mixed explicitly (UI can show both)
    if len(langs_present) >= 2:
        mixed = 'mixed'
    else:
        mixed = None

    result = {
        'primary': primary if not mixed else primary,  # primary remains dominant
        'languages': languages,
        'per_token': per_token
    }
    return result


# Optional: FastText hook (if user wants to plug lid.176.bin)
def detect_with_fasttext(text: str, ft_model=None) -> str:
    """
    If you have fastText language ID model (lid.176.bin) locally:
      import fasttext
      ft_model = fasttext.load_model('lid.176.bin')
      lang = detect_with_fasttext("text", ft_model)
    Returns ISO-like code (e.g. 'si', 'ta', 'en').
    """
    if not ft_model:
        return 'unknown'
    try:
        labels, probs = ft_model.predict(text.replace("\n"," "), k=1)
        if labels:
            lbl = labels[0].replace("__label__", "")
            return lbl
    except Exception:
        pass
    return 'unknown'
