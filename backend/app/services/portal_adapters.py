from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import asyncio
import random
import os
from datetime import datetime
from app.models.models import PortalType
from app.core.config import settings


class BasePortalAdapter(ABC):
    def __init__(self, portal: PortalType):
        self.portal = portal
        self.daily_cap = 50
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    @abstractmethod
    async def login(self, email: str, password: str) -> bool:
        pass
    
    @abstractmethod
    async def search_jobs(self, criteria: Dict[str, Any], max_results: int = 50) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    async def apply(self, job: Dict[str, Any], resume_path: str, profile: Dict[str, Any], cover_letter: Optional[str] = None) -> bool:
        pass
    
    async def init_browser(self, headless: bool = None):
        if headless is None:
            headless = settings.PLAYWRIGHT_HEADLESS
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process"
            ]
        )
        self.context = await self.browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.page = await self.context.new_page()
        
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = {runtime: {}};
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        """)
    
    async def close(self):
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
    
    async def human_delay(self, min_ms: int = 500, max_ms: int = 2000):
        await asyncio.sleep(random.uniform(min_ms / 1000, max_ms / 1000))
    
    async def human_type(self, selector: str, text: str, delay_range: tuple = (50, 150)):
        await self.page.click(selector)
        await self.human_delay(100, 300)
        for char in text:
            await self.page.keyboard.type(char)
            await asyncio.sleep(random.uniform(delay_range[0] / 1000, delay_range[1] / 1000))
    
    async def safe_click(self, selector: str, timeout: int = 5000) -> bool:
        try:
            await self.page.wait_for_selector(selector, timeout=timeout)
            await self.human_delay(200, 500)
            await self.page.click(selector)
            return True
        except Exception:
            return False
    
    async def safe_fill(self, selector: str, value: str, timeout: int = 5000) -> bool:
        try:
            await self.page.wait_for_selector(selector, timeout=timeout)
            await self.human_delay(200, 500)
            await self.page.fill(selector, "")
            await self.human_type(selector, value)
            return True
        except Exception:
            return False
    
    def get_session_path(self) -> str:
        return f"sessions/{self.portal.value}_session.json"
    
    async def save_session(self):
        if self.context:
            await self.context.storage_state(path=self.get_session_path())
    
    async def load_session(self) -> bool:
        path = self.get_session_path()
        if os.path.exists(path):
            try:
                self.context = await self.browser.new_context(
                    storage_state=path,
                    viewport={"width": 1366, "height": 768}
                )
                self.page = await self.context.new_page()
                return True
            except Exception:
                return False
        return False


class LinkedInAdapter(BasePortalAdapter):
    def __init__(self):
        super().__init__(PortalType.LINKEDIN)
        self.daily_cap = 25
        self.base_url = "https://www.linkedin.com"
    
    async def login(self, email: str, password: str) -> bool:
        await self.init_browser()
        
        if await self.load_session():
            await self.page.goto(f"{self.base_url}/feed")
            await self.human_delay(2000, 3000)
            if "feed" in self.page.url:
                return True
        
        await self.page.goto(f"{self.base_url}/login")
        await self.human_delay(1000, 2000)
        
        await self.safe_fill("#username", email)
        await self.human_delay(500, 1000)
        await self.safe_fill("#password", password)
        await self.human_delay(500, 1000)
        
        if await self.safe_click('button[type="submit"]'):
            await self.human_delay(3000, 5000)
            
            if "checkpoint" in self.page.url or "challenge" in self.page.url:
                print("LinkedIn: 2FA or challenge required - manual intervention needed")
                await self.page.wait_for_url("**/feed**", timeout=120000)
            
            if "feed" in self.page.url or "mynetwork" in self.page.url:
                await self.save_session()
                return True
        
        return False
    
    async def search_jobs(self, criteria: Dict[str, Any], max_results: int = 50) -> List[Dict[str, Any]]:
        keywords = criteria.get("keywords", "")
        location = criteria.get("location", "")
        remote = criteria.get("remote", "any")
        
        url = f"{self.base_url}/jobs/search/?keywords={keywords}&location={location}"
        if remote == "remote":
            url += "&f_WT=2"
        elif remote == "hybrid":
            url += "&f_WT=3"
        
        await self.page.goto(url)
        await self.human_delay(3000, 5000)
        
        jobs = []
        scroll_count = 0
        
        while len(jobs) < max_results and scroll_count < 10:
            cards = await self.page.query_selector_all(".job-card-container, .jobs-search-results__list-item, [data-job-id]")
            
            for card in cards[len(jobs):]:
                if len(jobs) >= max_results:
                    break
                
                try:
                    link = await card.query_selector("a.job-card-list__title, a.job-title, h3 a, a[data-control-name*='job']")
                    company_elem = await card.query_selector(".job-card-container__company-name, .artdeco-entity-lockup__subtitle, [data-control-name*='company']")
                    location_elem = await card.query_selector(".job-card-container__metadata-item, .job-search-card__location")
                    
                    if link:
                        title = await link.inner_text()
                        job_url = await link.get_attribute("href")
                        company = await company_elem.inner_text() if company_elem else ""
                        loc = await location_elem.inner_text() if location_elem else location
                        
                        if job_url and not job_url.startswith("http"):
                            job_url = self.base_url + job_url
                        
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": loc.strip(),
                            "url": job_url,
                            "portal": self.portal.value,
                            "external_id": job_url.split("/")[-2] if job_url else ""
                        })
                except Exception:
                    continue
            
            if len(jobs) < max_results:
                await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await self.human_delay(2000, 3000)
                scroll_count += 1
        
        return jobs[:max_results]
    
    async def apply(self, job: Dict[str, Any], resume_path: str, profile: Dict[str, Any], cover_letter: Optional[str] = None) -> bool:
        await self.page.goto(job["url"])
        await self.human_delay(3000, 5000)
        
        apply_btn = await self.page.query_selector("button.jobs-apply-button, button[aria-label*='Apply'], .jobs-apply-button")
        if not apply_btn:
            return False
        
        await apply_btn.click()
        await self.human_delay(2000, 3000)
        
        file_input = await self.page.query_selector('input[type="file"]')
        if file_input and resume_path:
            await file_input.set_input_files(resume_path)
            await self.human_delay(2000, 3000)
        
        if cover_letter:
            textarea = await self.page.query_selector('textarea[name*="cover"], textarea[id*="cover"]')
            if textarea:
                await textarea.fill(cover_letter)
                await self.human_delay(500, 1000)
        
        submit_btn = await self.page.query_selector('button[aria-label="Submit application"], button:has-text("Submit"), button[type="submit"]')
        if submit_btn:
            await submit_btn.click()
            await self.human_delay(3000, 5000)
            return True
        
        return False


class IndeedAdapter(BasePortalAdapter):
    def __init__(self):
        super().__init__(PortalType.INDEED)
        self.daily_cap = 50
        self.base_url = "https://www.indeed.com"
    
    async def login(self, email: str, password: str) -> bool:
        await self.init_browser()
        
        if await self.load_session():
            await self.page.goto(self.base_url)
            await self.human_delay(2000, 3000)
            return True
        
        await self.page.goto(f"{self.base_url}/account/login")
        await self.human_delay(1000, 2000)
        
        await self.safe_fill('input[name="email"], input[id="email"], input[type="email"]', email)
        await self.human_delay(500, 1000)
        
        if await self.safe_click('button[type="submit"], button:has-text("Continue")'):
            await self.human_delay(2000, 3000)
            await self.safe_fill('input[name="password"], input[id="password"], input[type="password"]', password)
            await self.human_delay(500, 1000)
            
            if await self.safe_click('button[type="submit"], button:has-text("Sign in")'):
                await self.human_delay(3000, 5000)
                await self.save_session()
                return True
        
        return False
    
    async def search_jobs(self, criteria: Dict[str, Any], max_results: int = 50) -> List[Dict[str, Any]]:
        keywords = criteria.get("keywords", "").replace(" ", "+")
        location = criteria.get("location", "").replace(" ", "+")
        remote = criteria.get("remote", "any")
        
        url = f"{self.base_url}/jobs?q={keywords}&l={location}"
        if remote == "remote":
            url += "&remotejob=1"
        
        await self.page.goto(url)
        await self.human_delay(3000, 5000)
        
        jobs = []
        page_num = 0
        
        while len(jobs) < max_results and page_num < 5:
            cards = await self.page.query_selector_all(".job_seen_beacon, .resultContent, [data-jk]")
            
            for card in cards[len(jobs):]:
                if len(jobs) >= max_results:
                    break
                
                try:
                    link = await card.query_selector("h2 a, .jobTitle a, a[data-jk]")
                    company_elem = await card.query_selector(".companyName, [data-testid='company-name']")
                    location_elem = await card.query_selector(".companyLocation, [data-testid='job-location']")
                    
                    if link:
                        title = await link.inner_text()
                        job_url = await link.get_attribute("href")
                        company = await company_elem.inner_text() if company_elem else ""
                        loc = await location_elem.inner_text() if location_elem else location
                        
                        if job_url and not job_url.startswith("http"):
                            job_url = self.base_url + job_url
                        
                        jk = job_url.split("jk=")[-1].split("&")[0] if "jk=" in job_url else ""
                        
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": loc.strip(),
                            "url": job_url,
                            "portal": self.portal.value,
                            "external_id": jk
                        })
                except Exception:
                    continue
            
            if len(jobs) < max_results:
                next_btn = await self.page.query_selector('a[data-testid="pagination-page-next"], a:has-text("Next")')
                if next_btn:
                    await next_btn.click()
                    await self.human_delay(3000, 5000)
                    page_num += 1
                else:
                    break
        
        return jobs[:max_results]
    
    async def apply(self, job: Dict[str, Any], resume_path: str, profile: Dict[str, Any], cover_letter: Optional[str] = None) -> bool:
        await self.page.goto(job["url"])
        await self.human_delay(3000, 5000)
        
        apply_btn = await self.page.query_selector("#indeedApplyButton, .indeed-apply-button, button:has-text('Apply now'), button:has-text('Apply on company site')")
        if not apply_btn:
            return False
        
        await apply_btn.click()
        await self.human_delay(3000, 5000)
        
        if "indeed.com" in self.page.url:
            file_input = await self.page.query_selector('input[type="file"]')
            if file_input and resume_path:
                await file_input.set_input_files(resume_path)
                await self.human_delay(2000, 3000)
            
            if cover_letter:
                textarea = await self.page.query_selector('textarea[name*="cover"], #coverLetter')
                if textarea:
                    await textarea.fill(cover_letter)
                    await self.human_delay(500, 1000)
            
            continue_btn = await self.page.query_selector('button:has-text("Continue"), button:has-text("Next"), button[type="submit"]')
            if continue_btn:
                await continue_btn.click()
                await self.human_delay(2000, 3000)
                
                submit_btn = await self.page.query_selector('button:has-text("Submit"), button:has-text("Apply")')
                if submit_btn:
                    await submit_btn.click()
                    await self.human_delay(3000, 5000)
                    return True
        
        return True


class NaukriAdapter(BasePortalAdapter):
    def __init__(self):
        super().__init__(PortalType.NAUKRI)
        self.daily_cap = 30
        self.base_url = "https://www.naukri.com"
    
    async def login(self, email: str, password: str) -> bool:
        await self.init_browser()
        
        if await self.load_session():
            await self.page.goto(self.base_url)
            await self.human_delay(2000, 3000)
            return "naukri.com" in self.page.url
        
        await self.page.goto(f"{self.base_url}/nlogin/login")
        await self.human_delay(1000, 2000)
        
        await self.safe_fill("#usernameField, input[name='username']", email)
        await self.human_delay(500, 1000)
        await self.safe_fill("#passwordField, input[name='password']", password)
        await self.human_delay(500, 1000)
        
        if await self.safe_click('button[type="submit"], button:has-text("Login")'):
            await self.human_delay(3000, 5000)
            if "naukri.com" in self.page.url:
                await self.save_session()
                return True
        
        return False
    
    async def search_jobs(self, criteria: Dict[str, Any], max_results: int = 50) -> List[Dict[str, Any]]:
        keywords = criteria.get("keywords", "").replace(" ", "-")
        location = criteria.get("location", "")
        
        url = f"{self.base_url}/{keywords}-jobs"
        if location:
            url += f"-in-{location.replace(' ', '-')}"
        
        await self.page.goto(url)
        await self.human_delay(3000, 5000)
        
        jobs = []
        
        cards = await self.page.query_selector_all(".srp-jobtuple-wrapper, .jobTuple, [data-job-id]")
        
        for card in cards[:max_results]:
            try:
                link = await card.query_selector("a.title, .title a, a[title]")
                company_elem = await card.query_selector(".companyInfo .subTitle, .companyName, a[href*='company']")
                location_elem = await card.query_selector(".location, .ellipsis")
                
                if link:
                    title = await link.inner_text()
                    job_url = await link.get_attribute("href")
                    company = await company_elem.inner_text() if company_elem else ""
                    loc = await location_elem.inner_text() if location_elem else location
                    
                    if job_url and not job_url.startswith("http"):
                        job_url = self.base_url + job_url
                    
                    jobs.append({
                        "title": title.strip(),
                        "company": company.strip(),
                        "location": loc.strip(),
                        "url": job_url,
                        "portal": self.portal.value,
                        "external_id": job_url.split("/")[-1] if job_url else ""
                    })
            except Exception:
                continue
        
        return jobs
    
    async def apply(self, job: Dict[str, Any], resume_path: str, profile: Dict[str, Any], cover_letter: Optional[str] = None) -> bool:
        await self.page.goto(job["url"])
        await self.human_delay(3000, 5000)
        
        apply_btn = await self.page.query_selector(".apply-button, button.apply, #apply-button, button:has-text('Apply')")
        if not apply_btn:
            return False
        
        await apply_btn.click()
        await self.human_delay(2000, 3000)
        
        return True


class InternshalaAdapter(BasePortalAdapter):
    def __init__(self):
        super().__init__(PortalType.INTERNSHALA)
        self.daily_cap = 20
        self.base_url = "https://internshala.com"
    
    async def login(self, email: str, password: str) -> bool:
        await self.init_browser()
        
        if await self.load_session():
            await self.page.goto(self.base_url)
            await self.human_delay(2000, 3000)
            return "internshala.com" in self.page.url
        
        await self.page.goto(f"{self.base_url}/login")
        await self.human_delay(1000, 2000)
        
        await self.safe_fill("#email, input[name='email']", email)
        await self.human_delay(500, 1000)
        await self.safe_fill("#password, input[name='password']", password)
        await self.human_delay(500, 1000)
        
        if await self.safe_click('button[type="submit"], button:has-text("Login")'):
            await self.human_delay(3000, 5000)
            if "internshala.com" in self.page.url:
                await self.save_session()
                return True
        
        return False
    
    async def search_jobs(self, criteria: Dict[str, Any], max_results: int = 50) -> List[Dict[str, Any]]:
        keywords = criteria.get("keywords", "").replace(" ", "%20")
        location = criteria.get("location", "")
        
        url = f"{self.base_url}/jobs/keywords-{keywords}"
        if location:
            url += f"/location-{location.replace(' ', '%20')}"
        
        await self.page.goto(url)
        await self.human_delay(3000, 5000)
        
        jobs = []
        
        cards = await self.page.query_selector_all(".individual_internship, .job_card, [data-internship-id]")
        
        for card in cards[:max_results]:
            try:
                link = await card.query_selector("a.view_detail_button, a.job-title-href, .profile a, h3 a")
                company_elem = await card.query_selector(".company_name, .company a, [href*='company']")
                
                if link:
                    title = await link.inner_text()
                    job_url = await link.get_attribute("href")
                    company = await company_elem.inner_text() if company_elem else ""
                    
                    if job_url and not job_url.startswith("http"):
                        job_url = self.base_url + job_url
                    
                    jobs.append({
                        "title": title.strip(),
                        "company": company.strip(),
                        "location": location,
                        "url": job_url,
                        "portal": self.portal.value,
                        "external_id": job_url.split("/")[-1] if job_url else ""
                    })
            except Exception:
                continue
        
        return jobs
    
    async def apply(self, job: Dict[str, Any], resume_path: str, profile: Dict[str, Any], cover_letter: Optional[str] = None) -> bool:
        await self.page.goto(job["url"])
        await self.human_delay(3000, 5000)
        
        apply_btn = await self.page.query_selector(".btn-apply, a.apply_now, button:has-text('Apply')")
        if not apply_btn:
            return False
        
        await apply_btn.click()
        await self.human_delay(2000, 3000)
        
        return True


ADAPTERS = {
    PortalType.LINKEDIN: LinkedInAdapter,
    PortalType.INDEED: IndeedAdapter,
    PortalType.NAUKRI: NaukriAdapter,
    PortalType.INTERNSHALA: InternshalaAdapter,
}


async def get_adapter(portal: PortalType) -> BasePortalAdapter:
    adapter_class = ADAPTERS.get(portal)
    if not adapter_class:
        raise ValueError(f"No adapter for portal: {portal}")
    return adapter_class()