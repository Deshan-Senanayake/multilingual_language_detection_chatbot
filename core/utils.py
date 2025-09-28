from datetime import datetime
from zoneinfo import ZoneInfo

COLOMBO_TZ = ZoneInfo("Asia/Colombo")

def now_colombo():
    return datetime.now(COLOMBO_TZ)

def fmt_time_en(dt): return dt.strftime("Current time is %I:%M %p")
def fmt_date_en(dt): return dt.strftime("Today's date is %Y-%m-%d")

def fmt_time_si(dt): return dt.strftime("දැන් වේලාව %I:%M %p")
def fmt_date_si(dt): return dt.strftime("අද දිනය %Y-%m-%d")

def fmt_time_ta(dt): return dt.strftime("இப்போது நேரம் %I:%M %p")
def fmt_date_ta(dt): return dt.strftime("இன்றைய தேதி %Y-%m-%d")
