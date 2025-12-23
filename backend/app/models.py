"""Pydantic models for requests and responses."""
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field


# Request Models
class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., description="User's message/query")
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default=None, 
        description="Previous conversation messages for context"
    )


# Skill Parameter Models
class ScoreMentorParams(BaseModel):
    """Parameters for SCORE Mentor Matcher skill."""
    industry_filter: Optional[str] = None
    expertise_filter: Optional[str] = None
    limit: Optional[int] = Field(default=10, ge=1, le=50)


class CalBusinessParams(BaseModel):
    """Parameters for Cal Business Registration Forms skill."""
    entity_type: Optional[str] = None


class ThomasnetParams(BaseModel):
    """Parameters for Thomasnet Vendor Scout skill."""
    search_term: str
    limit: Optional[int] = Field(default=5, ge=1, le=20)
    verified_only: Optional[bool] = False
    datadome: Optional[bool] = True  # Browser Use SDK should handle this


class GrantParams(BaseModel):
    """Parameters for California Grant Opportunities skill."""
    keywords: str
    include_active: Optional[bool] = True
    include_forecasted: Optional[bool] = True


class SafetyParams(BaseModel):
    """Parameters for Neighborhood Safety Assessment skill."""
    location: str
    radius_miles: Optional[float] = Field(default=0.5, ge=0.1, le=5.0)
    days_back: Optional[int] = Field(default=7, ge=1, le=28)


# LLM Extraction Response
class ExtractedParameters(BaseModel):
    """Structured output from LLM parameter extraction."""
    skills_to_call: List[str] = Field(
        default_factory=list,
        description="List of skill names to execute (e.g., 'score_mentor', 'cal_business', etc.)"
    )
    parameters: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict,
        description="Parameters for each skill, keyed by skill name"
    )
    missing_info: List[str] = Field(
        default_factory=list,
        description="Follow-up questions if critical parameters are missing"
    )
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Confidence level for extracted parameters"
    )
    business_context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Extracted business context (type, industry, description)"
    )
    location: Optional[str] = Field(
        default=None,
        description="Extracted location information"
    )


# Response Models
class SkillResult(BaseModel):
    """Result from a single skill execution."""
    skill_name: str
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    message: str = Field(..., description="Summary message from LLM")
    skills_executed: List[str] = Field(
        default_factory=list,
        description="List of skill names that were called"
    )
    results: Dict[str, SkillResult] = Field(
        default_factory=dict,
        description="Results from each skill execution"
    )
    follow_up_questions: List[str] = Field(
        default_factory=list,
        description="Any additional questions needed"
    )

