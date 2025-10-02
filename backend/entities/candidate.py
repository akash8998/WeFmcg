from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid

class JobRole(str, Enum):
    LOGISTICS = "logistics"
    SALES = "sales"
    BILLING = "billing"
    DELIVERY = "delivery"
    OTHER = "other"

class ExperienceLevel(str, Enum):
    FRESHER = "0-2 years"
    MID_LEVEL = "3-5 years"
    SENIOR = "6-8 years"
    EXPERT = "9+ years"

class Availability(str, Enum):
    IMMEDIATE = "immediate"
    ONE_MONTH = "1 month notice"
    TWO_MONTHS = "2 months notice"
    THREE_MONTHS = "3 months notice"

class CandidateStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SHORTLISTED = "shortlisted"
    CONTACTED = "contacted"

class WorkExperience(BaseModel):
    company_name: str
    job_title: str
    duration: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    responsibilities: List[str] = Field(default_factory=list)
    is_current: bool = False

class Education(BaseModel):
    institution: str
    degree: str
    field_of_study: str
    graduation_year: int
    grade: Optional[str] = None

class Certification(BaseModel):
    name: str
    issuing_organization: str
    issue_date: datetime
    expiry_date: Optional[datetime] = None
    credential_id: Optional[str] = None

class Candidate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: str
    current_location: str
    target_location: Optional[str] = None
    target_role: JobRole
    experience_level: ExperienceLevel
    availability: Availability
    status: CandidateStatus = CandidateStatus.ACTIVE
    
    # Profile Information
    profile_image: Optional[str] = None
    professional_summary: Optional[str] = None
    target_salary: Optional[str] = None
    
    # Skills
    key_skills: List[str] = Field(default_factory=list)
    
    # Experience and Education
    work_experience: List[WorkExperience] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: Optional[datetime] = None
    
    # Tracking
    shortlisted_by: List[str] = Field(default_factory=list)  # Owner IDs
    contacted_by: List[str] = Field(default_factory=list)    # Owner IDs

class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    current_location: str
    target_location: Optional[str] = None
    target_role: JobRole
    experience_level: ExperienceLevel
    availability: Availability
    professional_summary: Optional[str] = None
    target_salary: Optional[str] = None
    key_skills: List[str] = Field(default_factory=list)
    work_experience: List[WorkExperience] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)

class CandidateUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    current_location: Optional[str] = None
    target_location: Optional[str] = None
    target_role: Optional[JobRole] = None
    experience_level: Optional[ExperienceLevel] = None
    availability: Optional[Availability] = None
    professional_summary: Optional[str] = None
    target_salary: Optional[str] = None
    key_skills: Optional[List[str]] = None
    work_experience: Optional[List[WorkExperience]] = None
    education: Optional[List[Education]] = None
    certifications: Optional[List[Certification]] = None
    status: Optional[CandidateStatus] = None

class CandidateResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    current_location: str
    target_location: Optional[str] = None
    target_role: JobRole
    experience_level: ExperienceLevel
    availability: Availability
    status: CandidateStatus
    profile_image: Optional[str] = None
    professional_summary: Optional[str] = None
    target_salary: Optional[str] = None
    key_skills: List[str] = Field(default_factory=list)
    work_experience: List[WorkExperience] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    last_active: Optional[datetime] = None

class CandidateSearchFilters(BaseModel):
    job_title: Optional[str] = None
    keyword: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    job_role: Optional[JobRole] = None
    experience_level: Optional[ExperienceLevel] = None
    availability: Optional[Availability] = None
    key_skills: Optional[List[str]] = None
    limit: int = 50
    skip: int = 0