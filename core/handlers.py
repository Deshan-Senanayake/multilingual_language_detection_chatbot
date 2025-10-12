# -*- coding: utf-8 -*-
"""
Tiny rule/FAQ handlers for si/ta/en. Extend as needed.
"""
from __future__ import annotations
from typing import Dict, Tuple
import json, os, re
from .utils import (
    colombo_time_now, format_time_en, format_time_si, format_time_ta,
    format_date_en, format_date_si, format_date_ta
)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

def _load_json(name: str) -> Dict[str,str]:
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

FAQ_EN = _load_json("faq_en.json")
FAQ_SI = _load_json("faq_si.json")
FAQ_TA = _load_json("faq_ta.json")



def _normalize(text: str) -> str:
    t = text.strip().lower()
    t = re.sub(r"[!?.,;:]+$", "", t)
    return t

# Keyword sets for simple intents
EN_GREET = {"hi","hello","hey","good morning","good afternoon","good evening"}
EN_BYE   = {"bye","goodbye","see you"}
EN_THANK = {"thanks","thank you"}
EN_TIME  = {"what time is it now","time now","current time"}
EN_DATE  = {"what's today's date","what is today’s date","today date","todays date"}

SI_GREET = {"හෙලෝ","ආයුබෝවන්","සුභ උදෑසනක්","සුභ සන්ධ්‍යාවක්","සුභ සවසක්"}
SI_BYE   = {"ගමන් යන්නම්","හෙට හමුවෙමු","ආයෙත් හමු වෙමු"}
SI_THANK = {"ස්තුතියි","ඔබට ස්තුතියි"}
SI_TIME  = {"දැන් වේලාව කීයද","වේලාව කීයද"}
SI_DATE  = {"අද දිනය කුමක්ද","අද මොනවද දිනය","අද දිනය"}

TA_GREET = {"வணக்கம்","வணக்கம்!", "காலை வணக்கம்","மாலை வணக்கம்"}
TA_BYE   = {"பிரியாவிடை","பை","பின்னர் பார்க்கலாம்"}
TA_THANK = {"நன்றி","ரொம்ப நன்றி"}
TA_TIME  = {"இப்போது நேரம் என்ன","நேரம் என்ன","இப்போது நேரம்"}
TA_DATE  = {"இன்று தேதி என்ன","இன்றைய தேதி என்ன","இன்றைய தேதி"}

def _faq_lookup(text: str, lang: str) -> str | None:
    key = _normalize(text)
    if lang == "si":
        return FAQ_SI.get(key)
    if lang == "ta":
        return FAQ_TA.get(key)
    return FAQ_EN.get(key)

def _intent_match(text: str, lang: str) -> str | None:
    t = _normalize(text)
    if lang == "en":
        if any(g in t for g in EN_GREET): return "greet"
        if any(b in t for b in EN_BYE):   return "bye"
        if any(k in t for k in EN_THANK): return "thanks"
        if any(k in t for k in EN_TIME):  return "time"
        if any(k in t for k in EN_DATE):  return "date"
    elif lang == "si":
        if any(k in t for k in SI_GREET): return "greet"
        if any(k in t for k in SI_BYE):   return "bye"
        if any(k in t for k in SI_THANK): return "thanks"
        if any(k in t for k in SI_TIME):  return "time"
        if any(k in t for k in SI_DATE):  return "date"
    elif lang == "ta":
        if any(k in t for k in TA_GREET): return "greet"
        if any(k in t for k in TA_BYE):   return "bye"
        if any(k in t for k in TA_THANK): return "thanks"
        if any(k in t for k in TA_TIME):  return "time"
        if any(k in t for k in TA_DATE):  return "date"
    return None

def reply_en(text: str) -> str:
    # FAQ first
    ans = _faq_lookup(text, "en")
    if ans:
        return ans
    # intent rules
    intent = _intent_match(text, "en")
    if intent == "greet": return "Hello! How can I help you today?"
    if intent == "bye":   return "Goodbye!"
    if intent == "thanks":return "You're welcome!"
    if intent == "time":  return format_time_en(colombo_time_now())
    if intent == "date":  return format_date_en(colombo_time_now())
    return "Sorry, I don't know that yet. Try a simpler question."

def reply_si(text: str) -> str:
    ans = _faq_lookup(text, "si")
    if ans:
        return ans
    intent = _intent_match(text, "si")
    if intent == "greet": return "හෙලෝ! මම ඔබට කෙසේ උදව් කළ හැකිද?"
    if intent == "bye":   return "සුභ දවසක්!"
    if intent == "thanks":return "ඔබට ස්තුතියි!"
    if intent == "time":  return format_time_si(colombo_time_now())
    if intent == "date":  return format_date_si(colombo_time_now())
    return "සමාවෙන්න, ඒ පිළිබඳ තවම තොරතුරු නැහැ. කරුණාකර සරළ ප්‍රශ්නයක් අහන්න."

def reply_ta(text: str) -> str:
    ans = _faq_lookup(text, "ta")
    if ans:
        return ans
    intent = _intent_match(text, "ta")
    if intent == "greet": return "வணக்கம்! நான் உங்களுக்கு எப்படி உதவலாம்?"
    if intent == "bye":   return "நன்றி! பிறகு சந்திப்போம்."
    if intent == "thanks":return "வரவேற்கிறேன்!"
    if intent == "time":  return format_time_ta(colombo_time_now())
    if intent == "date":  return format_date_ta(colombo_time_now())
    return "மன்னிக்கவும், அதற்கான தகவல் இல்லை. தயவு செய்து எளிய கேள்வியை முயற்சிக்கவும்."

