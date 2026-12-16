from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from typing import List, Optional, Any
from datetime import datetime, timedelta
from app.api.deps import get_db, get_current_user
from app.models.models import (
    User, JobPosting, JobApplication, JobPreference, PortalType, ApplicationStatus, SearchSession
)
from app.schemas.schemas import (
    JobPosting as JobPostingSchema, JobApplication as JobApplicationSchema,
    JobApplicationUpdate, SearchCriteria, SearchSessionCreate, SearchSession as SearchSessionSchema,
    MatchResult, DashboardStats, JobPreference as JobPreferenceSchema,
    JobPreferenceCreate, JobPreferenceUpdate, PortalTypeSchema,
    ApplicationStatusSchema, BulkActionRequest
)
from app.services.job_automation import JobAutomationService
from app.services.ai_matching import ai_matching
from app.services.portal_adapters import get_adapter
from app.core.config import settings
import structlog

logger = structlog.get_logger()

router = APIRouter()


@router.get("/preferences", response_model=JobPreferenceSchema)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(JobPreference).where(JobPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = JobPreference(user_id=current_user.id)
        db.add(pref)
        await db.commit()
        await db.refresh(pref)
    return pref


@router.patch("/preferences", response_model=JobPreferenceSchema)
async def update_preferences(
    pref_in: JobPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(JobPreference).where(JobPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = JobPreference(user_id=current_user.id)
        db.add(pref)
    
    for field, value in pref_in.model_dump(exclude_unset=True).items():
        setattr(pref, field, value)
    
    await db.commit()
    await db.refresh(pref)
    return pref


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    
    total = await db.execute(
        select(func.count(JobApplication.id)).where(JobApplication.user_id == current_user.id)
    )
    total_applications = total.scalar() or 0
    
    applied = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.status == ApplicationStatus.APPLIED)
        )
    )
    applied_count = applied.scalar() or 0
    
    pending = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.status.in_([
                ApplicationStatus.PENDING, ApplicationStatus.SEARCHING, ApplicationStatus.FOUND,
                ApplicationStatus.MATCHING, ApplicationStatus.APPLYING
            ]))
        )
    )
    pending_count = pending.scalar() or 0
    
    interviews = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.status == ApplicationStatus.INTERVIEW)
        )
    )
    interviews_count = interviews.scalar() or 0
    
    offers = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.status == ApplicationStatus.OFFER)
        )
    )
    offers_count = offers.scalar() or 0
    
    rejected = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.status == ApplicationStatus.REJECTED)
        )
    )
    rejected_count = rejected.scalar() or 0
    
    match_rates = await db.execute(
        select(func.avg(JobApplication.match_score)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.match_score.is_not(None))
        )
    )
    avg_match = match_rates.scalar() or 0
    
    this_week = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.created_at >= week_ago)
        )
    )
    week_count = this_week.scalar() or 0
    
    this_month = await db.execute(
        select(func.count(JobApplication.id)).where(
            and_(JobApplication.user_id == current_user.id, JobApplication.created_at >= month_ago)
        )
    )
    month_count = this_month.scalar() or 0
    
    portal_stats = await db.execute(
        select(
            JobApplication.portal,
            func.count(JobApplication.id).label("count"),
            func.avg(JobApplication.match_score).label("avg_match")
        ).where(JobApplication.user_id == current_user.id).group_by(JobApplication.portal)
    )
    top_portals = [
        {"portal": row.portal.value, "count": row.count, "avg_match": float(row.avg_match or 0)}
        for row in portal_stats
    ]
    
    recent = await db.execute(
        select(JobApplication).where(JobApplication.user_id == current_user.id)
        .order_by(desc(JobApplication.created_at)).limit(10)
    )
    recent_apps = recent.scalars().all()
    
    return DashboardStats(
        total_applications=total_applications,
        applied=applied_count,
        pending=pending_count,
        interviews=interviews_count,
        offers=offers_count,
        rejected=rejected_count,
        match_rate=float(avg_match),
        applications_this_week=week_count,
        applications_this_month=month_count,
        top_portals=top_portals,
        recent_applications=recent_apps
    )


@router.get("/applications", response_model=List[JobApplicationSchema])
async def list_applications(
    status: Optional[ApplicationStatusSchema] = None,
    portal: Optional[PortalTypeSchema] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(JobApplication).where(JobApplication.user_id == current_user.id)
    
    if status:
        query = query.where(JobApplication.status == ApplicationStatus(status.value))
    if portal:
        query = query.where(JobApplication.portal == PortalType(portal.value))
    
    query = query.order_by(desc(JobApplication.created_at)).offset(offset).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/applications/{application_id}", response_model=JobApplicationSchema)
async def get_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(JobApplication).where(
            and_(JobApplication.id == application_id, JobApplication.user_id == current_user.id)
        )
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/applications/{application_id}", response_model=JobApplicationSchema)
async def update_application(
    application_id: int,
    app_in: JobApplicationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(JobApplication).where(
            and_(JobApplication.id == application_id, JobApplication.user_id == current_user.id)
        )
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if app_in.status is not None:
        app.status = ApplicationStatus(app_in.status.value)
    if app_in.notes is not None:
        app.notes = app_in.notes
    if app_in.interview_date is not None:
        app.interview_date = app_in.interview_date
    if app_in.offer_details is not None:
        app.offer_details = app_in.offer_details
    
    await db.commit()
    await db.refresh(app)
    return app


@router.post("/applications/bulk-action")
async def bulk_action_applications(
    action_req: BulkActionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(JobApplication).where(
            and_(
                JobApplication.id.in_(action_req.application_ids),
                JobApplication.user_id == current_user.id
            )
        )
    )
    apps = result.scalars().all()
    
    for app in apps:
        if action_req.action == "withdraw":
            app.status = ApplicationStatus.REJECTED
            app.notes = "Withdrawn by user"
        elif action_req.action == "mark_applied":
            app.status = ApplicationStatus.APPLIED
            app.applied_at = datetime.utcnow()
        elif action_req.action == "mark_interview":
            app.status = ApplicationStatus.INTERVIEW
    
    await db.commit()
    return {"message": f"Updated {len(aps)} applications"}


@router.post("/search", response_model=SearchSessionSchema)
async def start_job_search(
    search_in: SearchSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    primary_resume = await db.execute(
        select(Resume).where(Resume.user_id == current_user.id, Resume.is_primary == True)
    )
    resume = primary_resume.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=400, detail="No primary resume set. Please upload and set a primary resume.")
    
    preferences = await db.execute(
        select(JobPreference).where(JobPreference.user_id == current_user.id)
    )
    pref = preferences.scalar_one_or_none()
    
    criteria = search_in.criteria.model_dump()
    if not criteria.get("keywords") and resume.parsed_data:
        criteria["keywords"] = ", ".join(resume.parsed_data.get("skills", [])[:10])
    if not criteria.get("location") and pref and pref.locations:
        criteria["location"] = pref.locations[0]
    
    portals = criteria.get("portal", [p.value for p in PortalType])
    portals = [PortalType(p) for p in portals]
    
    session = SearchSession(
        user_id=current_user.id,
        name=search_in.name or f"Search {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
        criteria=criteria,
        status="running"
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    
    automation = JobAutomationService(db, current_user)
    await automation.run_search_session(session.id, criteria, portals, resume.id)
    
    await db.refresh(session)
    return session


@router.get("/search/history", response_model=List[SearchSessionSchema])
async def get_search_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(SearchSession).where(SearchSession.user_id == current_user.id)
        .order_by(desc(SearchSession.started_at)).limit(20)
    )
    return result.scalars().all()


@router.post("/match/{job_id}", response_model=MatchResult)
async def match_job(
    job_id: int,
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    job = await db.get(JobPosting, job_id)
    resume = await db.get(Resume, resume_id)
    
    if not job or not resume:
        raise HTTPException(status_code=404, detail="Job or resume not found")
    
    if resume.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    preferences = await db.execute(
        select(JobPreference).where(JobPreference.user_id == current_user.id)
    )
    pref = preferences.scalar_one_or_none()
    
    match_result = await ai_matching.calculate_match_score(
        resume.parsed_data,
        {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description or "",
            "requirements": job.requirements or "",
            "skills": job.skills or [],
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "is_remote": job.is_remote,
            "experience_level": job.experience_level,
            "job_type": job.job_type
        },
        {
            "desired_titles": pref.desired_titles if pref else [],
            "required_skills": pref.required_skills if pref else [],
            "preferred_skills": pref.preferred_skills if pref else [],
            "excluded_skills": pref.excluded_skills if pref else [],
            "locations": pref.locations if pref else [],
            "remote_preference": pref.remote_preference if pref else "any",
            "min_salary": pref.min_salary if pref else None,
            "max_salary": pref.max_salary if pref else None,
            "excluded_companies": pref.excluded_companies if pref else [],
            "min_match_score": pref.min_match_score if pref else 0.65
        }
    )
    
    return MatchResult(
        job_id=job.id,
        match_score=match_result["match_score"],
        match_reasons=match_result["match_reasons"],
        skill_gaps=match_result["skill_gaps"],
        experience_match=match_result["experience_match"],
        location_match=match_result["location_match"],
        salary_match=match_result["salary_match"],
        recommendation=match_result["recommendation"]
    )


@router.post("/apply/{job_id}")
async def apply_to_job(
    job_id: int,
    resume_id: int,
    portal: PortalTypeSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    automation = JobAutomationService(db, current_user)
    result = await automation.apply_to_specific_job(job_id, resume_id, PortalType(portal.value))
    return result


@router.post("/screening-answer/{application_id}")
async def answer_screening_question(
    application_id: int,
    question: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    automation = JobAutomationService(db, current_user)
    answer = await automation.answer_screening_question(application_id, question)
    return {"answer": answer}


@router.get("/portals", response_model=List[dict])
async def get_available_portals(
    current_user: User = Depends(get_current_user)
) -> Any:
    return [
        {"value": p.value, "label": p.value.title(), "daily_cap": 50}
        for p in PortalType
    ]