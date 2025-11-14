from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from src.core.database import get_db
from src.apps.auth.dependencies import get_active_user
from src.apps.auth.models import User
from .services import TutorialService
from .schemas import (
    TutorialStepResponse, TutorialStepCreate, TutorialStepUpdate,
    UserTutorialProgressResponse, CompleteTutorialRequest,
    TutorialOverviewResponse, TutorialGameData, GameTutorialStepResponse
)

router = APIRouter(prefix="/tutorial", tags=["Tutorial"])

@router.get("/overview", response_model=TutorialOverviewResponse)
def get_tutorial_overview(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Get tutorial overview with progress statistics."""
    service = TutorialService(db)
    return service.get_tutorial_overview(current_user.id)

@router.get("/game-data", response_model=TutorialGameData)
def get_tutorial_game_data(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Get game-like tutorial data with points, badges, achievements."""
    service = TutorialService(db)
    return service.get_tutorial_game_data(current_user.id)

@router.get("/steps", response_model=List[GameTutorialStepResponse])
def get_tutorial_steps(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Get all tutorial steps with user progress."""
    service = TutorialService(db)
    steps = service.get_all_tutorial_steps()
    
    # Convert to game tutorial steps with progress info
    game_steps = []
    for step in steps:
        progress = service.get_user_step_progress(current_user.id, step.id)
        
        game_step = GameTutorialStepResponse(
            id=step.id,
            step_number=step.step_number,
            title=step.title,
            description=step.description,
            target_element=step.target_element,
            position=step.position,
            action_type=step.action_type,
            action_data=step.action_data,
            content=step.content,
            image_url=step.image_url,
            is_interactive=step.is_interactive,
            is_active=step.is_active,
            created_at=step.created_at,
            updated_at=step.updated_at,
            points_reward=10,  # Standard points per step
            badge_unlock=_get_badge_for_step(step.step_number),
            celebration_message=_get_celebration_message(step.step_number),
            next_step_preview=_get_next_step_preview(step.step_number)
        )
        game_steps.append(game_step)
    
    return game_steps

@router.get("/steps/{step_number}", response_model=GameTutorialStepResponse)
def get_tutorial_step(
    step_number: int,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific tutorial step by number."""
    service = TutorialService(db)
    step = service.get_tutorial_step_by_number(step_number)
    
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutorial step not found"
        )
    
    return GameTutorialStepResponse(
        id=step.id,
        step_number=step.step_number,
        title=step.title,
        description=step.description,
        target_element=step.target_element,
        position=step.position,
        action_type=step.action_type,
        action_data=step.action_data,
        content=step.content,
        image_url=step.image_url,
        is_interactive=step.is_interactive,
        is_active=step.is_active,
        created_at=step.created_at,
        updated_at=step.updated_at,
        points_reward=10,
        badge_unlock=_get_badge_for_step(step.step_number),
        celebration_message=_get_celebration_message(step.step_number),
        next_step_preview=_get_next_step_preview(step.step_number)
    )

@router.post("/steps/{step_id}/start")
def start_tutorial_step(
    step_id: str,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Start a tutorial step."""
    service = TutorialService(db)
    
    # Verify step exists
    step = service.get_tutorial_step(step_id)
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutorial step not found"
        )
    
    progress = service.start_tutorial_step(current_user.id, step_id)
    
    return {
        "message": f"Started tutorial step: {step.title}",
        "step_id": step_id,
        "attempts": progress.attempts
    }

@router.post("/steps/{step_id}/complete")
def complete_tutorial_step(
    step_id: str,
    request: CompleteTutorialRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Complete a tutorial step."""
    service = TutorialService(db)
    
    # Verify step exists
    step = service.get_tutorial_step(step_id)
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutorial step not found"
        )
    
    progress = service.complete_tutorial_step(
        current_user.id, 
        step_id, 
        request.action_data
    )
    
    if not progress:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to complete tutorial step"
        )
    
    # Get updated game data
    game_data = service.get_tutorial_game_data(current_user.id)
    
    # Check if this is the last step
    overview = service.get_tutorial_overview(current_user.id)
    
    response_data = {
        "message": f"Completed tutorial step: {step.title}",
        "step_id": step_id,
        "points_earned": 10,
        "total_points": game_data.total_points,
        "current_level": game_data.user_level,
        "badges_earned": game_data.badges_earned,
        "tutorial_completed": overview.is_completed
    }
    
    # If tutorial is completed, mark user as tutorial completed
    if overview.is_completed:
        service.mark_tutorial_as_completed(current_user.id)
        response_data["celebration"] = {
            "title": "🎉 Tutorial Master! 🎉",
            "message": "Congratulations! You've completed the entire tutorial and unlocked all features!",
            "badge": "tutorial_master",
            "bonus_points": 50
        }
    
    return response_data

@router.get("/progress", response_model=List[UserTutorialProgressResponse])
def get_user_tutorial_progress(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Get user's tutorial progress."""
    service = TutorialService(db)
    progress_list = service.get_user_progress(current_user.id)
    return progress_list

@router.post("/skip")
def skip_tutorial(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Skip the entire tutorial."""
    service = TutorialService(db)
    
    # Mark user as tutorial completed
    success = service.mark_tutorial_as_completed(current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to skip tutorial"
        )
    
    return {
        "message": "Tutorial skipped successfully. You can access it anytime from settings.",
        "tutorial_completed": True
    }

@router.post("/reset")
def reset_tutorial(
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Reset tutorial progress."""
    service = TutorialService(db)
    
    # Delete all user progress
    user_progress = service.get_user_progress(current_user.id)
    for progress in user_progress:
        db.delete(progress)
    
    # Mark tutorial as not completed
    current_user.tutorial_completed = False
    db.commit()
    
    return {
        "message": "Tutorial progress reset successfully. You can start over!",
        "tutorial_completed": False
    }

# Admin endpoints for managing tutorial steps
@router.post("/admin/steps", response_model=TutorialStepResponse)
def create_tutorial_step(
    step_data: TutorialStepCreate,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Create a new tutorial step (Admin only)."""
    # TODO: Add admin role check
    service = TutorialService(db)
    return service.create_tutorial_step(step_data)

@router.put("/admin/steps/{step_id}", response_model=TutorialStepResponse)
def update_tutorial_step(
    step_id: str,
    step_data: TutorialStepUpdate,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db)
):
    """Update a tutorial step (Admin only)."""
    # TODO: Add admin role check
    service = TutorialService(db)
    
    updated_step = service.update_tutorial_step(step_id, step_data)
    if not updated_step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutorial step not found"
        )
    
    return updated_step

def _get_badge_for_step(step_number: int) -> Optional[str]:
    """Get badge unlock for specific step."""
    badge_map = {
        1: "first_step",
        5: "explorer",
        10: "master_learner"
    }
    return badge_map.get(step_number)

def _get_celebration_message(step_number: int) -> Optional[str]:
    """Get celebration message for specific step."""
    messages = {
        1: "🎉 Great start! You're on your way to mastering budget management!",
        3: "🚀 You're getting the hang of this! Keep going!",
        5: "⭐ Awesome progress! You've unlocked the Explorer badge!",
        7: "💪 You're a quick learner! Almost there!",
        10: "🏆 Tutorial Master! You've completed everything!"
    }
    return messages.get(step_number)

def _get_next_step_preview(step_number: int) -> Optional[str]:
    """Get preview of next step."""
    previews = {
        1: "Next: Learn how to create your first budget category",
        2: "Next: Set up your budget limits",
        3: "Next: Add your first expense",
        4: "Next: Explore expense tracking features",
        5: "Next: View your budget reports",
        6: "Next: Customize your categories",
        7: "Next: Set up budget alerts",
        8: "Next: Learn about advanced features",
        9: "Next: Complete your tutorial journey!"
    }
    return previews.get(step_number)