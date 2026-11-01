"Resume-based job search criteria (no manual keyword entry)."
TECH_TERMS = ["python","java","sql","aws","azure","gcp","docker","kubernetes","spark","hadoop","machine learning","deep learning","nlp","data engineering","etl","airflow","kafka","pandas","tensorflow","pytorch","react","node","flask","django","fastapi","power bi","tableau"]

def extract_keywords(resume_text):
    low = resume_text.lower()
    found = [t for t in TECH_TERMS if t in low]
    return ", ".join(found[:6]) if found else "software engineer"

def auto_criteria(resume_text):
    return {"keywords": extract_keywords(resume_text), "location": "Hyderabad", "remote": "any", "experience": "mid"}

