"""Resume parsing: extract text and basic profile fields."""
import re
from pypdf import PdfReader

def extract_text(path):
    try:
        r = PdfReader(path)
        return "\n".join(p.extract_text() or "" for p in r.pages)
    except Exception:
        return ""

def parse_profile(text):
    profile = {"name":"","email":"","phone":""}
    m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    if m: profile["email"]=m.group(0)
    m = re.search(r"(\+?\d[\d\s\-]{8,}\d)", text)
    if m: profile["phone"]=m.group(0).strip()
    # name: first non-empty line
    for line in text.splitlines():
        line=line.strip()
        if line and not re.search(r"@", line) and len(line.split())<=4:
            profile["name"]=line; break
    return profile

def load_profile(resume_path):
    text = extract_text(resume_path)
    prof = parse_profile(text)
    return prof, text
