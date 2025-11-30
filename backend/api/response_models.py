"""Standardized API Response Models for consistent frontend integration."""
from pydantic import BaseModel, Field
from typing import TypeVar, Generic, Optional, List, Any, Dict
from datetime import datetime

T = TypeVar('T')


class APIResponse(BaseModel, Generic[T]):
    """Standard API response wrapper for all endpoints."""
    success: bool = Field(..., description="Whether the request was successful")
    message: Optional[str] = Field(None, description="Human-readable message")
    data: Optional[T] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error details if success=False")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response for list endpoints."""
    success: bool = True
    items: List[T] = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    page: int = Field(1, description="Current page number")
    page_size: int = Field(10, description="Items per page")
    has_more: bool = Field(False, description="Whether there are more pages")
    
    @property
    def total_pages(self) -> int:
        """Calculate total pages."""
        return (self.total + self.page_size - 1) // self.page_size


# Common Response Models

class StatsData(BaseModel):
    """System statistics data."""
    database: Dict[str, Any] = Field(default_factory=dict)
    learning: Dict[str, Any] = Field(default_factory=dict)
    interviews: Dict[str, Any] = Field(default_factory=dict)


class JobMatchData(BaseModel):
    """Job match result data."""
    job_id: str
    job_title: str
    job_company: str
    job_location: Optional[str] = None
    match_score: float
    matching_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)


class JobMatchResponse(BaseModel):
    """Job matching endpoint response."""
    success: bool = True
    total_matches: int
    matches: List[JobMatchData]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ResumeUploadData(BaseModel):
    """Resume upload result data."""
    filename: str
    status: str
    message: str
    file_size: Optional[int] = None
    processing_status: Optional[str] = None


class QueryResultData(BaseModel):
    """Query processing result data."""
    route: str
    result: Dict[str, Any]
    confidence: Optional[float] = None


# Helper functions for creating responses

def success_response(
    data: Any,
    message: Optional[str] = None
) -> Dict[str, Any]:
    """Create a success response."""
    return {
        "success": True,
        "message": message,
        "data": data,
        "error": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def error_response(
    error: str,
    message: Optional[str] = None,
    status_code: int = 500
) -> Dict[str, Any]:
    """Create an error response."""
    return {
        "success": False,
        "message": message or "An error occurred",
        "data": None,
        "error": error,
        "timestamp": datetime.utcnow().isoformat()
    }
