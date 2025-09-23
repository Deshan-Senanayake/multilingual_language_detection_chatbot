# -*- coding: utf-8 -*-
from datetime import datetime
from zoneinfo import ZoneInfo

COLOMBO_TZ = ZoneInfo("Asia/Colombo")

def colombo_time_now():
    now = datetime.now(COLOMBO_TZ)
    return now

def format_time_si(dt):
    return dt.strftime("දැන් වේලාව %I:%M %p")

def format_time_ta(dt):
    # Tamil time phrase (simple)
    # "இப்போது நேரம் HH:MM AM/PM"
    return dt.strftime("இப்போது நேரம் %I:%M %p")

def format_time_en(dt):
    return dt.strftime("Current time is %I:%M %p")

def format_date_si(dt):
    # "අද දිනය YYYY-MM-DD"
    return dt.strftime("අද දිනය %Y-%m-%d")

def format_date_ta(dt):
    # "இன்றைய தேதி YYYY-MM-DD"
    return dt.strftime("இன்றைய தேதி %Y-%m-%d")

def format_date_en(dt):
    return dt.strftime("Today's date is %Y-%m-%d")
