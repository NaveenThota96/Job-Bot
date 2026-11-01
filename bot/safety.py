"""Safety: daily caps, delays, captcha detection."""
import time, random, os
from .storage.db import daily_count, bump_daily

DEFAULT_CAPS = {"linkedin":25,"indeed":50,"naukri":30,"internshala":20}

def cap_for(portal):
    return int(os.environ.get(f"MAX_{portal.upper()}", DEFAULT_CAPS.get(portal,20)))

def can_apply(portal):
    return daily_count(portal) < cap_for(portal)

def human_delay():
    time.sleep(random.uniform(2,6))

def apply_delay():
    time.sleep(random.uniform(30,90))

def captcha_present(page):
    try:
        html = page.content().lower()
        return "captcha" in html or "recaptcha" in html or "hcaptcha" in html
    except Exception:
        return False
