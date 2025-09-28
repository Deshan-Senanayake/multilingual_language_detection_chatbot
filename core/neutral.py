# -*- coding: utf-8 -*-
"""
Neutral token / emoji detection for ambiguous short messages.
"""

import re

NEUTRAL_WORDS = {
    "ok", "okay", "k", "kk", "hmm", "hmmm", "hm",
    "yes", "no", "yeah", "yep", "nope",
    "lol", "haha", "hehe", "hihi", "huh", "hmmm",
    "🤔", "👍", "👌", "👏", "🙂", "😀", "😁", "😂", "🤣", "😅", "😆"
}

# Simple regex for "..." or similar filler
DOTS = re.compile(r"^\.*$")

def is_neutral(text: str) -> bool:
    if not text or not text.strip():
        return True
    t = text.strip().lower()
    if t in NEUTRAL_WORDS:
        return True
    if DOTS.match(t):
        return True
    return False
