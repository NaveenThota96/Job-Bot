"""CLI entry point."""
import os, argparse
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
from bot.storage.db import init
from bot.credentials import load_creds, session_path
from bot.search import auto_criteria
from bot.safety import can_apply, apply_delay, bump_daily
from bot.portals import ADAPTERS
from bot.notify import send
from bot.resume import load_profile

def run_portal(name, criteria, resume_path, profile, resume_text):
    if not can_apply(name):
        print(f"[{name}] daily cap reached"); return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("playwright not installed")
        return
    adapter = ADAPTERS[name]()
    creds = load_creds(name)
    urls = {"linkedin":"https://www.linkedin.com/login","indeed":"https://secure.indeed.com/auth","naukri":"https://www.naukri.com/nlogin/login","internshala":"https://internshala.com/login"}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context(storage_state=str(session_path(name)) if session_path(name).exists() else None)
        page = ctx.new_page()
        sp = session_path(name)
        if sp.exists():
            pass  # reuse saved session
        elif not (creds and creds[0] and creds[1]):
            page.goto(urls.get(name,""))
            input(f"[{name}] Log in manually in the browser, then press Enter...")
        else:
            if not adapter.login(page, creds):
                send("Login failed", f"Portal {name} login failed")
                browser.close(); return
        os.makedirs("sessions", exist_ok=True)
        try:
            ctx.storage_state(path=str(sp))
        except Exception:
            pass
        jobs = adapter.search_jobs(page, criteria)
        print(f"[{name}] found {len(jobs)} jobs")
        if not jobs:
            print(f"[{name}] no jobs found; check selectors/login")
        for job in jobs:
            if not can_apply(name):
                break
            try:
                ok = adapter.apply(page, job, resume_path, profile)
                status = "applied" if ok else "failed"
            except Exception as e:
                status = "error"; print(e)
            from bot.storage.db import record
            record(name, job.get("url",""), job.get("title",""), job.get("company",""), status)
            if status == "applied":
                bump_daily(name)
            apply_delay()
        browser.close()

def main():
    init()
    os.makedirs("sessions", exist_ok=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run","dashboard","init"])
    args = ap.parse_args()
    if args.cmd == "init":
        init(); print("db initialized"); return
    if args.cmd == "dashboard":
        import subprocess; subprocess.run(["python","dashboard/app.py"]); return
    resume_path = input("Resume PDF path: ").strip().strip('"')
    profile, resume_text = load_profile(resume_path)
    criteria = auto_criteria(resume_text)
    print("Auto criteria:", criteria)
    if not profile.get("name"): profile["name"]=input("Full name: ").strip()
    else: print("Name from resume:", profile["name"])
    if not profile.get("email"): profile["email"]=input("Email: ").strip()
    else: print("Email from resume:", profile["email"])
    if not profile.get("phone"): profile["phone"]=input("Phone: ").strip()
    else: print("Phone from resume:", profile["phone"])
    portals = input("Portals (comma): ").strip().split(",")
    for pl in [x.strip() for x in portals if x.strip()]:
        if pl in ADAPTERS:
            print(f"=== {pl} ==="); run_portal(pl, criteria, resume_path, profile, resume_text)
    send("JobBot run complete", "Daily run finished.")

if __name__ == "__main__":
    main()
