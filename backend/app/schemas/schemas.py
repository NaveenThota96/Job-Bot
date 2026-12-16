from pydantic import BaseModel, EmailStr, HttpUrl, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from app.models.models import PortalType, ApplicationStatus


class PortalTypeSchema(str, Enum):
    LINKEDIN = "linkedin"
    INDEED = "indeed"
    NAUKRI = "naukri"
    INTERNSHALA = "internshala"
    GLASSDOOR = "glassdoor"
    WELLFOUND = "wellfound"


class ApplicationStatusSchema(str, Enum):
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


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ResumeBase(BaseModel):
    filename: str
    is_primary: bool = False


class ResumeCreate(ResumeBase):
    file_path: str
    file_size: int
    mime_type: str


class ResumeUpdate(BaseModel):
    is_primary: Optional[bool] = None
    desired_roles: Optional[List[str]] = None
    locations: Optional[List[str]] = None
    salary_expectation: Optional[Dict[str, Any]] = None


class ResumeParsedData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = []
    experience: List[Dict[str, Any]] = []
    education: List[Dict[str, Any]] = []
    projects: List[Dict[str, Any]] = []
    certifications: List[Dict[str, Any]] = []
    languages: List[Dict[str, Any]] = []
    experience_years: Optional[float] = None
    current_role: Optional[str] = None


class Resume(ResumeBase):
    id: int
    user_id: int
    file_path: str
    file_size: int
    mime_type: str
    parsed_data: Optional[ResumeParsedData] = None
    raw_text: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: Optional[float] = None
    current_role: Optional[str] = None
    desired_roles: Optional[List[str]] = None
    locations: Optional[List[str]] = None
    salary_expectation: Optional[Dict[str, Any]] = None
    is_primary: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobPreferenceBase(BaseModel):
    desired_titles: Optional[List[str]] = None
    excluded_titles: Optional[List[str]] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    excluded_skills: Optional[List[str]] = None
    min_experience_years: Optional[float] = None
    max_experience_years: Optional[float] = None
    locations: Optional[List[str]] = None
    remote_preference: str = "any"
    job_types: Optional[List[str]] = None
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    currency: str = "USD"
    excluded_companies: Optional[List[str]] = None
    preferred_companies: Optional[List[str]] = None
    company_sizes: Optional[List[str]] = None
    industries: Optional[List[str]] = None
    visa_sponsorship_required: bool = False
    relocation_willing: bool = False
    daily_application_limit: int = 20
    auto_apply_enabled: bool = False
    min_match_score: float = 0.65


class JobPreferenceCreate(JobPreferenceBase):
    pass


class JobPreferenceUpdate(JobPreferenceBase):
    pass


class JobPreference(JobPreferenceBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PortalCredentialBase(BaseModel):
    portal: PortalTypeSchema
    email: EmailStr


class PortalCredentialCreate(PortalCredentialBase):
    password: str


class PortalCredentialUpdate(BaseModel):
    password: Optional[str] = None
    is_active: Optional[bool] = None


class PortalCredential(PortalCredentialBase):
    id: int
    user_id: int
    is_active: bool
    last_login: Optional[datetime] = None
    login_error: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobPostingBase(BaseModel):
    portal: PortalTypeSchema
    external_id: str
    url: HttpUrl
    title: str
    company: str
    company_logo: Optional[str] = None
    location: Optional[str] = None
    is_remote: bool = False
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    benefits: Optional[str] = None
    skills: Optional[List[str]] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: str = "USD"
    posted_date: Optional[datetime] = None
    expires_date: Optional[datetime] = None


class JobPosting(JobPostingBase):
    id: int
    scraped_at: datetime
    
    class Config:
        from_attributes = True


class JobApplicationBase(BaseModel):
    job_posting_id: int
    resume_id: Optional[int] = None


class JobApplicationCreate(JobApplicationBase):
    pass


class JobApplicationUpdate(BaseModel):
    status: Optional[ApplicationStatusSchema] = None
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None
    offer_details: Optional[Dict[str, Any]] = None


class JobApplication(JobApplicationBase):
    id: int
    user_id: int
    portal: PortalTypeSchema
    status: ApplicationStatusSchema
    match_score: Optional[float] = None
    match_details: Optional[Dict[str, Any]] = None
    applied_at: Optional[datetime] = None
    response_received_at: Optional[datetime] = None
    interview_date: Optional[datetime] = None
    offer_details: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    retry_count: int
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    job_posting: Optional[JobPosting] = None
    resume: Optional[Resume] = None
    
    class Config:
        from_attributes = True


class SearchCriteria(BaseModel):
    keywords: Optional[str] = None
    location: Optional[str] = None
    remote: Optional[str] = "any"
    experience: Optional[str] = None
    job_type: Optional[str] = None
    salary_min: Optional[int] = None
    portal: Optional[List[PortalTypeSchema]] = None


class SearchSessionCreate(BaseModel):
    name: Optional[str] = None
    criteria: SearchCriteria


class SearchSession(BaseModel):
    id: int
    user_id: int
    name: Optional[str] = None
    criteria: SearchCriteria
    status: str
    jobs_found: int
    jobs_matched: int
    jobs_applied: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    
    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_applications: int
    applied: int
    pending: int
    interviews: int
    offers: int
    rejected: int
    match_rate: float
    applications_this_week: int
    applications_this_month: int
    top_portals: List[Dict[str, Any]]
    recent_applications: List[JobApplication]


class MatchResult(BaseModel):
    job_id: int
    match_score: float
    match_reasons: List[str]
    skill_gaps: List[str]
    experience_match: bool
    location_match: bool
    salary_match: bool
    recommendation: str


class BulkActionRequest(BaseModel):
    application_ids: List[int]
    action: str