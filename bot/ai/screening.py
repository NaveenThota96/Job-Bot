"""AI helpers for screening questions and job matching."""
import os

def answer_question(question, resume_text, job_description, client=None):
    if client is None:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        except Exception:
            return None
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    prompt = (
        "You are helping a job applicant. Given the resume and job description, "
        "answer the screening question concisely and professionally (2-4 sentences). "
        "If you cannot answer confidently, reply with SKIP.\n\n"
        f"RESUME:\n{resume_text[:3000]}\n\nJOB:\n{job_description[:2000]}\n\n"
        f"QUESTION: {question}\n\nANSWER:"
    )
    try:
        r = client.chat.completions.create(model=model, messages=[{"role":"user","content":prompt}], temperature=0.4)
        ans = r.choices[0].message.content.strip()
        if ans.upper().startswith("SKIP"):
            return None
        return ans
    except Exception:
        return None

def match_score(resume_text, job_description, client=None):
    # simple keyword overlap fallback
    r = set(resume_text.lower().split())
    j = set(job_description.lower().split())
    if not j:
        return 0.0
    return len(r & j) / max(len(j), 1)
