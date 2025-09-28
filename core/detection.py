from typing import Dict, List, Tuple
import regex as re
from .translit import guess_transliterated_lang


# Sinhala: U+0D80–U+0DFF
# Tamil:   U+0B80–U+0BFF
SINHALA_RANGE = (0x0D80, 0x0DFF)
TAMIL_RANGE   = (0x0B80, 0x0BFF)

# Words = Letter + combining marks/digits/underscore-like joins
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
    # choose dominant script for the token
    lang = max(counts, key=counts.get)
    return lang if counts[lang] > 0 else 'other'

def detect_language(text: str) -> Dict:

    if not text or not text.strip():
        return {'primary':'unknown','languages':[], 'per_token':[]}

    tokens = WORD_RE.findall(text)
    per_token: List[Tuple[str,str]] = []
    token_counts = {'si':0,'ta':0,'en':0,'other':0}

    total_tokens = sum(token_counts.values())
    if total_tokens == 0:
        confidence = 0.0
    else:
        top_count = max(token_counts.values())
        confidence = top_count / total_tokens


    first_lang = None
    for tok in tokens:
        lang = classify_token(tok)
        per_token.append((tok, lang))
        token_counts[lang] += 1
        if first_lang is None and lang in ('si','ta','en'):
            first_lang = lang


    langs_present = [l for l in ('si','ta','en') if token_counts[l] > 0]

    if len(langs_present) == 0:
        primary = 'unknown'
    elif len(langs_present) == 1:
        primary = langs_present[0]
    else:
        # Mixed: choose dominant by token count
        primary = max(('si','ta','en'), key=lambda l: token_counts[l])

        # If we only saw 'en' (Latin) but it might be transliterated si/ta, try guessing
    only_en = (len(langs_present) == 1 and langs_present[0] == 'en')
    no_lang = (len(langs_present) == 0)
    if only_en or no_lang:
        guess = guess_transliterated_lang(text)
        if guess in ('si','ta'):
            # Overwrite primary & languages to reflect transliteration guess
            primary = guess
            langs_present = [guess]
            # Note: per_token stays as-is (Latin tokens). You can add a flag if you want.
            # e.g., include 'transliterated': True in the return dict if useful.


        return {
            'primary': primary,
            'languages': langs_present,
            'per_token': per_token,
            'counts': {'si': token_counts['si'], 'ta': token_counts['ta'], 'en': token_counts['en']},
            'first_lang': first_lang,
            'confidence': confidence
        }


