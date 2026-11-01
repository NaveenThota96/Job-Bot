"""Portal adapters (Playwright-based)."""
try:
    from playwright.sync_api import sync_playwright
    HAS_PW = True
except Exception:
    HAS_PW = False

from .base import PortalAdapter

class LinkedInAdapter(PortalAdapter):
    name = "linkedin"; daily_cap = 25
    def login(self, page, creds):
        if not creds[0]: return False
        page.goto("https://www.linkedin.com/login")
        page.fill("#username", creds[0]); page.fill("#password", creds[1]); page.click('button[type="submit"]')
        page.wait_for_timeout(3000)
        return "feed" in page.url or "mynetwork" in page.url
    def search_jobs(self, page, criteria):
        kw = criteria.get("keywords",""); loc = criteria.get("location","")
        page.goto(f"https://www.linkedin.com/jobs/search/?keywords={kw}&location={loc}")
        page.wait_for_timeout(2000)
        cards = page.query_selector_all(".job-card-container")
        out = []
        for c in cards[:20]:
            a = c.query_selector("a")
            if a:
                out.append({"title": a.inner_text().strip(), "url": a.get_attribute("href"), "company": ""})
        return out
    def apply(self, page, job, resume_path, profile):
        page.goto(job["url"]); page.wait_for_timeout(2000)
        btn = page.query_selector("button.jobs-apply-button")
        if not btn: return False
        btn.click(); page.wait_for_timeout(1500)
        # resume upload if file input present
        fi = page.query_selector('input[type="file"]')
        if fi and resume_path:
            fi.set_input_files(resume_path)
        # submit
        sub = page.query_selector('button[aria-label="Submit application"]')
        if sub:
            sub.click(); page.wait_for_timeout(2000)
            return True
        return False

class IndeedAdapter(PortalAdapter):
    name = "indeed"; daily_cap = 50
    def login(self, page, creds):
        if not creds[0]: return False
        page.goto("https://secure.indeed.com/auth")
        page.fill('input[name="__email"]', creds[0]); 
        try: page.click('button[type="submit"]')
        except: pass
        page.wait_for_timeout(2000)
        return True
    def search_jobs(self, page, criteria):
        kw = criteria.get("keywords",""); loc = criteria.get("location","")
        page.goto(f"https://www.indeed.com/jobs?q={kw}&l={loc}")
        page.wait_for_timeout(2000)
        cards = page.query_selector_all(".job_seen_beacon")
        out = []
        for c in cards[:20]:
            a = c.query_selector("h2 a")
            if a:
                out.append({"title": a.inner_text().strip(), "url": "https://www.indeed.com"+a.get_attribute("href"), "company": ""})
        return out
    def apply(self, page, job, resume_path, profile):
        page.goto(job["url"]); page.wait_for_timeout(2000)
        btn = page.query_selector("#indeedApplyButton, .indeed-apply-button")
        if not btn: return False
        btn.click(); page.wait_for_timeout(2000)
        return True

class NaukriAdapter(PortalAdapter):
    name = "naukri"; daily_cap = 30
    def login(self, page, creds):
        if not creds[0]: return False
        page.goto("https://www.naukri.com/nlogin/login")
        page.fill("#usernameField", creds[0]); page.fill("#passwordField", creds[1]); page.click('button[type="submit"]')
        page.wait_for_timeout(3000)
        return "naukri.com" in page.url
    def search_jobs(self, page, criteria):
        kw = criteria.get("keywords","").replace(" ","-")
        page.goto(f"https://www.naukri.com/{kw}-jobs")
        page.wait_for_timeout(2000)
        cards = page.query_selector_all(".srp-jobtuple-wrapper")
        out = []
        for c in cards[:20]:
            a = c.query_selector("a.title")
            if a:
                out.append({"title": a.inner_text().strip(), "url": a.get_attribute("href"), "company": ""})
        return out
    def apply(self, page, job, resume_path, profile):
        page.goto(job["url"]); page.wait_for_timeout(2000)
        btn = page.query_selector(".apply-button, button.apply")
        if not btn: return False
        btn.click(); page.wait_for_timeout(2000)
        return True

class InternshalaAdapter(PortalAdapter):
    name = "internshala"; daily_cap = 20
    def login(self, page, creds):
        if not creds[0]: return False
        page.goto("https://internshala.com/login")
        page.fill("#email", creds[0]); page.fill("#password", creds[1]); page.click('button[type="submit"]')
        page.wait_for_timeout(3000)
        return "internshala.com" in page.url
    def search_jobs(self, page, criteria):
        kw = criteria.get("keywords","").replace(" ","%20")
        page.goto(f"https://internshala.com/jobs/keywords-{kw}")
        page.wait_for_timeout(2000)
        cards = page.query_selector_all(".individual_internship")
        out = []
        for c in cards[:20]:
            a = c.query_selector("a.view_detail_button, a.job-title-href")
            if a:
                out.append({"title": a.inner_text().strip(), "url": "https://internshala.com"+a.get_attribute("href"), "company": ""})
        return out
    def apply(self, page, job, resume_path, profile):
        page.goto(job["url"]); page.wait_for_timeout(2000)
        btn = page.query_selector(".btn-apply, a.apply_now")
        if not btn: return False
        btn.click(); page.wait_for_timeout(2000)
        return True

ADAPTERS = {
    "linkedin": LinkedInAdapter,
    "indeed": IndeedAdapter,
    "naukri": NaukriAdapter,
    "internshala": InternshalaAdapter,
}
