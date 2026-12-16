import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.models import (
    User, Resume, JobPreference, PortalCredential, JobPosting,
    JobApplication, DailyApplicationCount, SearchSession, PortalType, ApplicationStatus
)
from app.services.portal_adapters import get_adapter, BasePortalAdapter
from app.services.ai_matching import ai_matching
from app.services.resume_parser import resume_parser
from app.core.config import settings
from app.core.security import encrypt_password, decrypt_password
import structlog

logger = structlog.get_logger()


class JobAutomationService:
    def __init__(self, db: AsyncSession, user: User):
        self.db = db
        self.user = user
        self.adapters: Dict[PortalType, BasePortalAdapter] = {}
    
    async def run_search_session(
        self,
        session_id: int,
        criteria: Dict[str, Any],
        portals: List[PortalType],
        resume_id: int
    ) -> Dict[str, Any]:
        session = await self.db.get(SearchSession, session_id)
        if not session:
            raise ValueError("Search session not found")
        
        resume = await self.db.get(Resume, resume_id)
        if not resume or not resume.parsed_data:
            raise ValueError("Resume not found or not parsed")
        
        preferences = await self._get_preferences()
        
        all_jobs = []
        matched_jobs = []
        applied_jobs = []
        
        for portal in portals:
            try:
                adapter = await get_adapter(portal)
                await adapter.init_browser()
                
                creds = await self._get_credentials(portal)
                if not creds:
                    logger.warning(f"No credentials for {portal.value}")
                    continue
                
                logged_in = await adapter.login(creds.email, decrypt_password(creds.password_encrypted))
                if not logged_in:
                    logger.warning(f"Login failed for {portal.value}")
                    creds.login_error = "Login failed"
                    await self.db.commit()
                    continue
                
                creds.last_login = datetime.utcnow()
                creds.login_error = None
                await self.db.commit()
                
                jobs = await adapter.search_jobs(criteria, max_results=100)
                session.jobs_found += len(jobs)
                all_jobs.extend(jobs)
                
                for job in jobs:
                    existing = await self.db.execute(
                        select(JobPosting).where(JobPosting.url == job["url"])
                    )
                    job_posting = existing.scalar_one_or_none()
                    
                    if not job_posting:
                        job_posting = JobPosting(
                            portal=portal,
                            external_id=job["external_id"],
                            url=job["url"],
                            title=job["title"],
                            company=job["company"],
                            location=job["location"],
                            scraped_at=datetime.utcnow()
                        )
                        self.db.add(job_posting)
                        await self.db.flush()
                    
                    match_result = await ai_matching.calculate_match_score(
                        resume.parsed_data,
                        {
                            "title": job_posting.title,
                            "company": job_posting.company,
                            "location": job_posting.location,
                            "description": job_posting.description or "",
                            "requirements": job_posting.requirements or "",
                            "skills": job_posting.skills or [],
                            "salary_min": job_posting.salary_min,
                            "salary_max": job_posting.salary_max,
                            "is_remote": job_posting.is_remote,
                            "experience_level": job_posting.experience_level,
                            "job_type": job_posting.job_type
                        },
                        preferences
                    )
                    
                    if match_result["match_score"] >= (preferences.get("min_match_score", 0.65) if preferences else 0.65):
                        matched_jobs.append({
                            "job_posting": job_posting,
                            "match_result": match_result
                        })
                        session.jobs_matched += 1
                        
                        if preferences.get("auto_apply_enabled", False):
                            daily_count = await self._get_daily_count(portal)
                            limit = preferences.get("daily_application_limit", 20)
                            
                            if daily_count < limit:
                                applied = await self._apply_to_job(
                                    adapter, job_posting, resume, match_result, preferences
                                )
                                if applied:
                                    applied_jobs.append(job_posting)
                                    session.jobs_applied += 1
                
                await adapter.close()
                
            except Exception as e:
                logger.error(f"Error with portal {portal.value}", error=str(e))
                session.error = str(e)
        
        session.status = "completed"
        session.completed_at = datetime.utcnow()
        await self.db.commit()
        
        return {
            "jobs_found": session.jobs_found,
            "jobs_matched": session.jobs_matched,
            "jobs_applied": session.jobs_applied,
            "matched_jobs": matched_jobs,
            "applied_jobs": applied_jobs
        }
    
    async def _apply_to_job(
        self,
        adapter: BasePortalAdapter,
        job_posting: JobPosting,
        resume: Resume,
        match_result: Dict[str, Any],
        preferences: Optional[Dict[str, Any]]
    ) -> bool:
        existing = await self.db.execute(
            select(JobApplication).where(
                and_(
                    JobApplication.user_id == self.user.id,
                    JobApplication.job_posting_id == job_posting.id
                )
            )
        )
        if existing.scalar_one_or_none():
            return False
        
        cover_letter = None
        if preferences and preferences.get("generate_cover_letters", False):
            cover_letter = await ai_matching.generate_cover_letter(
                resume.parsed_data,
                {
                    "title": job_posting.title,
                    "company": job_posting.company,
                    "description": job_posting.description or "",
                    "requirements": job_posting.requirements or ""
                }
            )
        
        success = await adapter.apply(job_posting.__dict__, resume.file_path, resume.parsed_data, cover_letter)
        
        application = JobApplication(
            user_id=self.user.id,
            job_posting_id=job_posting.id,
            resume_id=resume.id,
            portal=job_posting.portal,
            status=ApplicationStatus.APPLIED if success else ApplicationStatus.FAILED,
            match_score=match_result["match_score"],
            match_details=match_result,
            applied_at=datetime.utcnow() if success else None,
            error_message=None if success else "Application failed",
            notes=f"Auto-applied via JobBot Pro. Match: {match_result['match_score']:.0%}"
        )
        
        self.db.add(application)
        
        if success:
            await self._increment_daily_count(job_posting.portal)
        
        await self.db.commit()
        return success
    
    async def _get_preferences(self) -> Optional[Dict[str, Any]]:
        result = await self.db.execute(
            select(JobPreference).where(JobPreference.user_id == self.user.id)
        )
        pref = result.scalar_one_or_none()
        if pref:
            return {
                "desired_titles": pref.desired_titles,
                "required_skills": pref.required_skills,
                "preferred_skills": pref.preferred_skills,
                "excluded_skills": pref.excluded_skills,
                "locations": pref.locations,
                "remote_preference": pref.remote_preference,
                "min_salary": pref.min_salary,
                "max_salary": pref.max_salary,
                "excluded_companies": pref.excluded_companies,
                "daily_application_limit": pref.daily_application_limit,
                "auto_apply_enabled": pref.auto_apply_enabled,
                "min_match_score": pref.min_match_score,
                "generate_cover_letters": True
            }
        return None
    
    async def _get_credentials(self, portal: PortalType) -> Optional[PortalCredential]:
        result = await self.db.execute(
            select(PortalCredential).where(
                and_(
                    PortalCredential.user_id == self.user.id,
                    PortalCredential.portal == portal,
                    PortalCredential.is_active == True
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def _get_daily_count(self, portal: PortalType) -> int:
        today = date.today().isoformat()
        result = await self.db.execute(
            select(DailyApplicationCount).where(
                and_(
                    DailyApplicationCount.user_id == self.user.id,
                    DailyApplicationCount.portal == portal,
                    DailyApplicationCount.date == today
                )
            )
        )
        record = result.scalar_one_or_none()
        return record.count if record else 0
    
    async def _increment_daily_count(self, portal: PortalType):
        today = date.today().isoformat()
        result = await self.db.execute(
            select(DailyApplicationCount).where(
                and_(
                    DailyApplicationCount.user_id == self.user.id,
                    DailyApplicationCount.portal == portal,
                    DailyApplicationCount.date == today
                )
            )
        )
        record = result.scalar_one_or_none()
        if record:
            record.count += 1
        else:
            record = DailyApplicationCount(
                user_id=self.user.id,
                portal=portal,
                date=today,
                count=1
            )
            self.db.add(record)
        await self.db.commit()
    
    async def apply_to_specific_job(
        self,
        job_posting_id: int,
        resume_id: int,
        portal: PortalType
    ) -> Dict[str, Any]:
        job_posting = await self.db.get(JobPosting, job_posting_id)
        resume = await self.db.get(Resume, resume_id)
        
        if not job_posting or not resume:
            return {"success": False, "error": "Job or resume not found"}
        
        preferences = await self._get_preferences()
        
        match_result = await ai_matching.calculate_match_score(
            resume.parsed_data,
            {
                "title": job_posting.title,
                "company": job_posting.company,
                "location": job_posting.location,
                "description": job_posting.description or "",
                "requirements": job_posting.requirements or "",
                "skills": job_posting.skills or [],
                "salary_min": job_posting.salary_min,
                "salary_max": job_posting.salary_max,
                "is_remote": job_posting.is_remote,
                "experience_level": job_posting.experience_level,
                "job_type": job_posting.job_type
            },
            preferences
        )
        
        adapter = await get_adapter(portal)
        await adapter.init_browser()
        
        creds = await self._get_credentials(portal)
        if not creds:
            return {"success": False, "error": "No credentials for portal"}
        
        logged_in = await adapter.login(creds.email, decrypt_password(creds.password_encrypted))
        if not logged_in:
            return {"success": False, "error": "Login failed"}
        
        success = await self._apply_to_job(adapter, job_posting, resume, match_result, preferences)
        
        await adapter.close()
        
        return {"success": success, "match_score": match_result["match_score"]}
    
    async def answer_screening_question(
        self,
        application_id: int,
        question: str
    ) -> Optional[str]:
        application = await self.db.get(JobApplication, application_id)
        if not application:
            return None
        
        resume = await self.db.get(Resume, application.resume_id)
        job_posting = await self.db.get(JobPosting, application.job_posting_id)
        
        if not resume or not job_posting:
            return None
        
        return await ai_matching.answer_screening_question(
            question,
            resume.parsed_data,
            {
                "title": job_posting.title,
                "company": job_posting.company,
                "description": job_posting.description or "",
                "requirements": job_posting.requirements or ""
            }
        )


job_automation = JobAutomationService