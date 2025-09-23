# -*- coding: utf-8 -*-
"""
Routing decision based on detection result.
"""
from typing import Dict

def choose_language(detect_result: Dict) -> str:
    """
    Returns 'si' | 'ta' | 'en' as primary language.
    For mixed inputs, dominant language is used.
    """
    primary = detect_result.get('primary', 'en')
    if primary in ('si','ta','en'):
        return primary
    # fallback if unknown
    langs = detect_result.get('languages') or []
    for l in ('si','ta','en'):
        if l in langs:
            return l
    return 'en'
