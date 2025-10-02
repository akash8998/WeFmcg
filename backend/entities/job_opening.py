from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid
from entities.candidate import JobRole, ExperienceLevel

class JobType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"

class JobStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    EXPIRED = "expired"

class JobPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class JobOpening(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    company_id: str  # Owner/Company ID
    
    # Job Details
    job_role: JobRole
    job_type: JobType
    experience_required: ExperienceLevel
    location: str
    salary_range: Optional[str] = None
    
    # Requirements
    required_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    
    # Job Configuration
    status: JobStatus = JobStatus.DRAFT
    priority: JobPriority = JobPriority.MEDIUM
    positions_available: int = 1
    application_deadline: Optional[datetime] = None
    
    # Tracking
    applications_count: int = 0
    views_count: int = 0
    shortlisted_count: int = 0
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

class JobOpeningCreate(BaseModel):
    title: str
    description: str
    job_role: JobRole
    job_type: JobType
    experience_required: ExperienceLevel
    location: str
    salary_range: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    priority: JobPriority = JobPriority.MEDIUM
    positions_available: int = 1
    application_deadline: Optional[datetime] = None

class JobOpeningUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    job_role: Optional[JobRole] = None
    job_type: Optional[JobType] = None
    experience_required: Optional[ExperienceLevel] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    required_skills: Optional[List[str]] = None
    qualifications: Optional[List[str]] = None
    responsibilities: Optional[List[str]] = None
    status: Optional[JobStatus] = None
    priority: Optional[JobPriority] = None
    positions_available: Optional[int] = None
    application_deadline: Optional[datetime] = None

class JobOpeningResponse(BaseModel):
    id: str
    title: str
    description: str
    company_id: str
    company_name: Optional[str] = None
    job_role: JobRole
    job_type: JobType
    experience_required: ExperienceLevel
    location: str
    salary_range: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    status: JobStatus
    priority: JobPriority
    positions_available: int
    application_deadline: Optional[datetime] = None
    applications_count: int = 0
    views_count: int = 0
    shortlisted_count: int = 0
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None