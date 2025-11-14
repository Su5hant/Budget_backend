from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime

class TutorialStepBase(BaseModel):
    step_number: int
    title: str = Field(..., max_length=200)
    description: str
    target_element: Optional[str] = None
    position: str = Field(default="bottom", pattern="^(top|bottom|left|right|center)$")
    action_type: str = Field(..., pattern="^(click|input|navigation|info|wait)$")
    action_data: Optional[Dict[str, Any]] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    is_interactive: bool = True

class TutorialStepCreate(TutorialStepBase):
    pass

class TutorialStepUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    target_element: Optional[str] = None
    position: Optional[str] = Field(None, pattern="^(top|bottom|left|right|center)$")
    action_type: Optional[str] = Field(None, pattern="^(click|input|navigation|info|wait)$")
    action_data: Optional[Dict[str, Any]] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    is_interactive: Optional[bool] = None
    is_active: Optional[bool] = None

class TutorialStepResponse(TutorialStepBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserTutorialProgressBase(BaseModel):
    completed: bool = False
    attempts: int = 0

class UserTutorialProgressCreate(UserTutorialProgressBase):
    step_id: str

class UserTutorialProgressUpdate(BaseModel):
    completed: Optional[bool] = None
    attempts: Optional[int] = None

class UserTutorialProgressResponse(UserTutorialProgressBase):
    id: str
    user_id: str
    step_id: str
    started_at: datetime
    completed_at: Optional[datetime]
    step: TutorialStepResponse
    
    class Config:
        from_attributes = True

class TutorialOverviewResponse(BaseModel):
    total_steps: int
    completed_steps: int
    progress_percentage: float
    current_step: Optional[TutorialStepResponse]
    is_completed: bool

class CompleteTutorialRequest(BaseModel):
    step_id: str
    action_data: Optional[Dict[str, Any]] = None

class TutorialGameData(BaseModel):
    """Game-like tutorial data with achievements, points, etc."""
    user_level: int = 1
    total_points: int = 0
    badges_earned: List[str] = []
    current_streak: int = 0
    achievements: List[Dict[str, Any]] = []

class GameTutorialStepResponse(TutorialStepResponse):
    """Enhanced tutorial step with game elements"""
    points_reward: int = 10
    badge_unlock: Optional[str] = None
    celebration_message: Optional[str] = None
    next_step_preview: Optional[str] = None