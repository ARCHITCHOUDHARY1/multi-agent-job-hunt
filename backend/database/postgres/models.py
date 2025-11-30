"""
SQLAlchemy Models for PostgreSQL Database
Structured storage for jobs, users, applications, interviews, etc.
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from backend.database.postgres.connection import Base


# ==================== Job Models ====================

class Job(Base):
    """Job postings with structured metadata."""
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Basic Info
    title = Column(String(500), nullable=False, index=True)
    company = Column(String(500), nullable=False, index=True)
    location = Column(String(500), index=True)
    job_type = Column(String(100))  # Full-time, Part-time, Contract, etc.
    
    # Description & Requirements
    description = Column(Text)
    requirements = Column(Text)
    skills_required = Column(JSON)  # List of required skills
    experience_level = Column(String(100))  # Entry, Mid, Senior, etc.
    
    # Compensation
    salary_min = Column(Float)
    salary_max = Column(Float)
    salary_currency = Column(String(10), default="USD")
    
    # Metadata
    posted_date = Column(DateTime)
    application_url = Column(String(1000))
    source = Column(String(200))  # LinkedIn, Indeed, etc.
    
    # Vector Reference (ChromaDB)
    chroma_id = Column(String(255), index=True)  # Reference to ChromaDB embedding
    
    # Match Statistics
    total_matches = Column(Integer, default=0)
    avg_match_score = Column(Float, default=0.0)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_job_search', 'title', 'company', 'location'),
        Index('idx_job_active', 'is_active', 'posted_date'),
    )


# ==================== User/Resume Models ====================

class Resume(Base):
    """User resume metadata."""
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Basic Info
    name = Column(String(500))
    email = Column(String(500), index=True)
    phone = Column(String(50))
    
    # Professional Info
    current_role = Column(String(500))
    experience_years = Column(Float)
    education = Column(JSON)  # List of education entries
    skills = Column(JSON)  # List of skills
    
    # Content
    full_text = Column(Text)
    summary = Column(Text)
    
    # Vector Reference
    chroma_id = Column(String(255), index=True)
    
    # Statistics
    total_applications = Column(Integer, default=0)
    total_interviews = Column(Integer, default=0)
    
    # Timestamps
    uploaded_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    applications = relationship("Application", back_populates="resume", cascade="all, delete-orphan")
    interviews = relationship("Interview", back_populates="resume", cascade="all, delete-orphan")


# ==================== Application Models ====================

class Application(Base):
    """Job applications tracking."""
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    
    # Application Details
    status = Column(String(100), default="pending")  # pending, submitted, reviewing, interview, rejected, accepted
    match_score = Column(Float)
    
    # Documents
    cover_letter = Column(Text)
    custom_resume = Column(Text)  # Tailored resume if generated
    
    # Communication
    recipient_email = Column(String(500))
    subject_line = Column(String(1000))
    
    # Timeline
    applied_at = Column(DateTime, default=func.now())
    status_updated_at = Column(DateTime, default=func.now())
    
    # Notes
    notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    job = relationship("Job", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")
    
    # Indexes
    __table_args__ = (
        Index('idx_application_status', 'status', 'applied_at'),
        Index('idx_application_job', 'job_id', 'status'),
    )


# ==================== Interview Models ====================

class Interview(Base):
    """Interview scheduling and tracking."""
    __tablename__ = "interviews"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    
    # Interview Details
    company = Column(String(500), nullable=False)
    position = Column(String(500), nullable=False)
    interview_type = Column(String(100))  # phone, technical, behavioral, panel, etc.
    
    # Scheduling
    scheduled_at = Column(DateTime)
    duration_minutes = Column(Integer)
    location = Column(String(1000))  # Physical address or video link
    
    # Preparation
    prep_materials = Column(JSON)  # Questions, topics, etc.
    prep_completed = Column(Boolean, default=False)
    
    # Results
    status = Column(String(100), default="scheduled")  # scheduled, completed, cancelled, rescheduled
    outcome = Column(String(100))  # passed, rejected, pending
    feedback = Column(Text)
    rating = Column(Integer)  # 1-10
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    resume = relationship("Resume", back_populates="interviews")
    
    # Indexes
    __table_args__ = (
        Index('idx_interview_schedule', 'scheduled_at', 'status'),
    )


# ==================== Learning Models ====================

class LearningPlan(Base):
    """Learning roadmaps and progress tracking."""
    __tablename__ = "learning_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Plan Details
    title = Column(String(500), nullable=False)
    target_skills = Column(JSON)  # List of skills to learn
    duration_days = Column(Integer)
    difficulty = Column(String(100))  # beginner, intermediate, advanced
    
    # Content
    roadmap = Column(JSON)  # Structured learning path
    resources = Column(JSON)  # Links, books, courses
    
    # Progress
    days_completed = Column(Integer, default=0)
    hours_invested = Column(Float, default=0.0)
    completion_percentage = Column(Float, default=0.0)
    
    # Status
    status = Column(String(100), default="active")  # active, completed, paused, abandoned
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime)


# ==================== Cache Metadata ====================

class CacheMetadata(Base):
    """Track cache entries and invalidation."""
    __tablename__ = "cache_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(500), unique=True, index=True, nullable=False)
    
    # Metadata
    category = Column(String(100), index=True)  # job_search, match_result, etc.
    related_ids = Column(JSON)  # IDs of related entities
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    expires_at = Column(DateTime)
    last_accessed = Column(DateTime, default=func.now())
    access_count = Column(Integer, default=0)
