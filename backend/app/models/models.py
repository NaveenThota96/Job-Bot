from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Enum as SQLEnum, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import enum
from datetime import datetime
from typing import Optional, List, Dict, Any


class PortalType(str, enum.Enum):
    LINKEDIN = "linkedin"
    INDEED = "indeed"
    NAUKRI = "naukri"
    INTERNSHALA = "internshala"
    GLASSDOOR = "glassdoor"
    WELLFOUND = "wellfound"


class ApplicationStatus(str, enum.Enum):
    PENDING = "pending"
    SEARCHING = "searching"
    FOUND = "found"
    MATCHING = "matching"
    APPLYING = "applying"
    APPLIED = "applied"
    FAILED = "failed"
    REJECTED = "rejected"
    INTERVIEW = "interview"
    OFFER = "offer"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    job_preferences = relationship("JobPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    portal_credentials = relationship("PortalCredential", back_populates="user", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    
    parsed_data = Column(JSON, nullable=True)
    raw_text = Column(Text, nullable=True)
    skills = Column(JSON, nullable=True)
    experience_years = Column(Float, nullable=True)
    current_role = Column(String(255), nullable=True)
    desired_roles = Column(JSON, nullable=True)
    locations = Column(JSON, nullable=True)
    salary_expectation = Column(JSON, nullable=True)
    
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="resumes")


class JobPreference(Base):
    __tablename__ = "job_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    desired_titles = Column(JSON, nullable=True)
    excluded_titles = Column(JSON, nullable=True)
    required_skills = Column(JSON, nullable=True)
    preferred_skills = Column(JSON, nullable=True)
    excluded_skills = Column(JSON, nullable=True)
    
    min_experience_years = Column(Float, nullable=True)
    max_experience_years = Column(Float, nullable=True)
    
    locations = Column(JSON, nullable=True)
    remote_preference = Column(String(50), default="any")
    job_types = Column(JSON, nullable=True)
    
    min_salary = Column(Integer, nullable=True)
    max_salary = Column(Integer, nullable=True)
    currency = Column(String(10), default="USD")
    
    excluded_companies = Column(JSON, nullable=True)
    preferred_companies = Column(JSON, nullable=True)
    company_sizes = Column(JSON, nullable=True)
    industries = Column(JSON, nullable=True)
    
    visa_sponsorship_required = Column(Boolean, default=False)
    relocation_willing = Column(Boolean, default=False)
    
    daily_application_limit = Column(Integer, default=20)
    auto_apply_enabled = Column(Boolean, default=False)
    min_match_score = Column(Float, default=0.65)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="job_preferences")


class PortalCredential(Base):
    __tablename__ = "portal_credentials"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portal = Column(SQLEnum(PortalType), nullable=False)
    email = Column(String(255), nullable=False)
    password_encrypted = Column(String(500), nullable=False)
    session_data = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    login_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="portal_credentials")
    
    __table_args__ = (Index("ix_user_portal", "user_id", "portal", unique=True),)


class JobPosting(Base):
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, index=True)
    portal = Column(SQLEnum(PortalType), nullable=False, index=True)
    external_id = Column(String(255), nullable=False, index=True)
    url = Column(String(1000), nullable=False, unique=True)
    
    title = Column(String(500), nullable=False)
    company = Column(String(255), nullable=False)
    company_logo = Column(String(1000), nullable=True)
    location = Column(String(255), nullable=True)
    is_remote = Column(Boolean, default=False)
    job_type = Column(String(100), nullable=True)
    experience_level = Column(String(100), nullable=True)
    
    description = Column(Text, nullable=True)
    requirements = Column(Text, nullable=True)
    responsibilities = Column(Text, nullable=True)
    benefits = Column(Text, nullable=True)
    skills = Column(JSON, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    salary_currency = Column(String(10), default="USD")
    
    posted_date = Column(DateTime(timezone=True), nullable=True)
    expires_date = Column(DateTime(timezone=True), nullable=True)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    
    applications = relationship("JobApplication", back_populates="job_posting")


class JobApplication(Base):
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=True)
    
    portal = Column(SQLEnum(PortalType), nullable=False, index=True)
    status = Column(SQLEnum(ApplicationStatus), default=ApplicationStatus.PENDING, index=True)
    match_score = Column(Float, nullable=True)
    match_details = Column(JSON, nullable=True)
    
    applied_at = Column(DateTime(timezone=True), nullable=True)
    response_received_at = Column(DateTime(timezone=True), nullable=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    offer_details = Column(JSON, nullable=True)
    
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="applications")
    job_posting = relationship("JobPosting", back_populates="applications")
    resume = relationship("Resume")
    
    __table_args__ = (Index("ix_user_status", "user_id", "status"),)


class DailyApplicationCount(Base):
    __tablename__ = "daily_application_counts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    portal = Column(SQLEnum(PortalType), nullable=False)
    date = Column(String(10), nullable=False, index=True)
    count = Column(Integer, default=0)
    
    __table_args__ = (Index("ix_user_portal_date", "user_id", "portal", "date", unique=True),)


class SearchSession(Base):
    __tablename__ = "search_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=True)
    criteria = Column(JSON, nullable=False)
    status = Column(String(50), default="running")
    jobs_found = Column(Integer, default=0)
    jobs_matched = Column(Integer, default=0)
    jobs_applied = Column(Integer, default=0)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error = Column(Text, nullable=True)