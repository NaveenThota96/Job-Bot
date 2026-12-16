import os
import uuid
import shutil
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.api.deps import get_db, get_current_user, validate_file_type
from app.models.models import User, Resume as ResumeModel
from app.schemas.schemas import Resume as ResumeSchema, ResumeCreate, ResumeUpdate, ResumeParsedData
from app.services.resume_parser import resume_parser
from app.core.config import settings

router = APIRouter()

UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=ResumeSchema)
async def upload_resume(
    file: UploadFile = Depends(validate_file_type),
    is_primary: bool = Form(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    file_size = os.path.getsize(file_path)
    
    parsed_data = resume_parser.parse(file_path, file.content_type)
    
    if is_primary:
        await db.execute(
            select(ResumeModel).where(ResumeModel.user_id == current_user.id, ResumeModel.is_primary == True)
        )
        for r in (await db.execute(select(ResumeModel).where(ResumeModel.user_id == current_user.id, ResumeModel.is_primary == True))).scalars():
            r.is_primary = False
    
    resume = ResumeModel(
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        mime_type=file.content_type,
        parsed_data=parsed_data,
        raw_text=None,
        skills=parsed_data.get("skills", []),
        experience_years=parsed_data.get("experience_years"),
        current_role=parsed_data.get("current_role"),
        desired_roles=[],
        locations=[],
        salary_expectation={},
        is_primary=is_primary
    )
    
    db.add(resume)
    await db.commit()
    await db.refresh(resume)
    
    return resume


@router.get("/", response_model=List[ResumeSchema])
async def list_resumes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(ResumeModel).where(ResumeModel.user_id == current_user.id).order_by(ResumeModel.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{resume_id}", response_model=ResumeSchema)
async def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(ResumeModel).where(ResumeModel.id == resume_id, ResumeModel.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@router.patch("/{resume_id}", response_model=ResumeSchema)
async def update_resume(
    resume_id: int,
    resume_in: ResumeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(ResumeModel).where(ResumeModel.id == resume_id, ResumeModel.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    if resume_in.is_primary is not None and resume_in.is_primary:
        await db.execute(
            select(ResumeModel).where(ResumeModel.user_id == current_user.id, ResumeModel.is_primary == True)
        )
        for r in (await db.execute(select(ResumeModel).where(ResumeModel.user_id == current_user.id, ResumeModel.is_primary == True))).scalars():
            r.is_primary = False
    
    if resume_in.is_primary is not None:
        resume.is_primary = resume_in.is_primary
    if resume_in.desired_roles is not None:
        resume.desired_roles = resume_in.desired_roles
    if resume_in.locations is not None:
        resume.locations = resume_in.locations
    if resume_in.salary_expectation is not None:
        resume.salary_expectation = resume_in.salary_expectation
    
    await db.commit()
    await db.refresh(resume)
    return resume


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(ResumeModel).where(ResumeModel.id == resume_id, ResumeModel.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    if os.path.exists(resume.file_path):
        os.remove(resume.file_path)
    
    await db.delete(resume)
    await db.commit()
    
    return {"message": "Resume deleted successfully"}


@router.post("/{resume_id}/reparse", response_model=ResumeSchema)
async def reparse_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(ResumeModel).where(ResumeModel.id == resume_id, ResumeModel.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    parsed_data = resume_parser.parse(resume.file_path, resume.mime_type)
    
    resume.parsed_data = parsed_data
    resume.skills = parsed_data.get("skills", [])
    resume.experience_years = parsed_data.get("experience_years")
    resume.current_role = parsed_data.get("current_role")
    
    await db.commit()
    await db.refresh(resume)
    return resume