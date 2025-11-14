from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from .models import TutorialStep, UserTutorialProgress
from .schemas import (
    TutorialStepCreate, TutorialStepUpdate, UserTutorialProgressCreate,
    TutorialOverviewResponse, TutorialGameData
)

class TutorialService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all_tutorial_steps(self, active_only: bool = True) -> List[TutorialStep]:
        """Get all tutorial steps, optionally filter by active status."""
        query = self.db.query(TutorialStep).order_by(TutorialStep.step_number)
        if active_only:
            query = query.filter(TutorialStep.is_active == True)
        return query.all()
    
    def get_tutorial_step(self, step_id: str) -> Optional[TutorialStep]:
        """Get a specific tutorial step by ID."""
        return self.db.query(TutorialStep).filter(TutorialStep.id == step_id).first()
    
    def get_tutorial_step_by_number(self, step_number: int) -> Optional[TutorialStep]:
        """Get tutorial step by step number."""
        return self.db.query(TutorialStep).filter(
            and_(TutorialStep.step_number == step_number, TutorialStep.is_active == True)
        ).first()
    
    def create_tutorial_step(self, step_data: TutorialStepCreate) -> TutorialStep:
        """Create a new tutorial step."""
        db_step = TutorialStep(
            id=str(uuid.uuid4()),
            **step_data.dict()
        )
        self.db.add(db_step)
        self.db.commit()
        self.db.refresh(db_step)
        return db_step
    
    def update_tutorial_step(self, step_id: str, step_data: TutorialStepUpdate) -> Optional[TutorialStep]:
        """Update an existing tutorial step."""
        db_step = self.get_tutorial_step(step_id)
        if not db_step:
            return None
        
        update_data = step_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_step, field, value)
        
        self.db.commit()
        self.db.refresh(db_step)
        return db_step
    
    def delete_tutorial_step(self, step_id: str) -> bool:
        """Delete a tutorial step."""
        db_step = self.get_tutorial_step(step_id)
        if not db_step:
            return False
        
        self.db.delete(db_step)
        self.db.commit()
        return True
    
    def get_user_progress(self, user_id: str) -> List[UserTutorialProgress]:
        """Get user's tutorial progress."""
        return self.db.query(UserTutorialProgress).filter(
            UserTutorialProgress.user_id == user_id
        ).all()
    
    def get_user_step_progress(self, user_id: str, step_id: str) -> Optional[UserTutorialProgress]:
        """Get user's progress for a specific step."""
        return self.db.query(UserTutorialProgress).filter(
            and_(
                UserTutorialProgress.user_id == user_id,
                UserTutorialProgress.step_id == step_id
            )
        ).first()
    
    def start_tutorial_step(self, user_id: str, step_id: str) -> UserTutorialProgress:
        """Start or resume a tutorial step for a user."""
        existing_progress = self.get_user_step_progress(user_id, step_id)
        
        if existing_progress:
            existing_progress.attempts += 1
            self.db.commit()
            self.db.refresh(existing_progress)
            return existing_progress
        
        # Create new progress entry
        progress = UserTutorialProgress(
            id=str(uuid.uuid4()),
            user_id=user_id,
            step_id=step_id,
            attempts=1
        )
        self.db.add(progress)
        self.db.commit()
        self.db.refresh(progress)
        return progress
    
    def complete_tutorial_step(self, user_id: str, step_id: str, action_data: Optional[Dict] = None) -> Optional[UserTutorialProgress]:
        """Mark a tutorial step as completed."""
        progress = self.get_user_step_progress(user_id, step_id)
        
        if not progress:
            # Create progress entry if it doesn't exist
            progress = self.start_tutorial_step(user_id, step_id)
        
        if not progress.completed:
            progress.completed = True
            progress.completed_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(progress)
        
        return progress
    
    def get_tutorial_overview(self, user_id: str) -> TutorialOverviewResponse:
        """Get tutorial overview with progress statistics."""
        # Get all active tutorial steps
        all_steps = self.get_all_tutorial_steps(active_only=True)
        total_steps = len(all_steps)
        
        # Get user's completed steps
        user_progress = self.get_user_progress(user_id)
        completed_steps = sum(1 for p in user_progress if p.completed)
        
        # Calculate progress percentage
        progress_percentage = (completed_steps / total_steps * 100) if total_steps > 0 else 0
        
        # Find current step (next uncompleted step)
        completed_step_ids = {p.step_id for p in user_progress if p.completed}
        current_step = None
        
        for step in all_steps:
            if step.id not in completed_step_ids:
                current_step = step
                break
        
        is_completed = completed_steps == total_steps
        
        return TutorialOverviewResponse(
            total_steps=total_steps,
            completed_steps=completed_steps,
            progress_percentage=round(progress_percentage, 2),
            current_step=current_step,
            is_completed=is_completed
        )
    
    def get_tutorial_game_data(self, user_id: str) -> TutorialGameData:
        """Get game-like tutorial data with points, badges, etc."""
        user_progress = self.get_user_progress(user_id)
        completed_count = sum(1 for p in user_progress if p.completed)
        
        # Calculate level based on completed steps
        user_level = min((completed_count // 3) + 1, 10)  # Level up every 3 steps, max level 10
        
        # Calculate points (10 points per completed step, bonus for streaks)
        total_points = completed_count * 10
        
        # Calculate current streak
        current_streak = self._calculate_streak(user_progress)
        
        # Determine badges earned
        badges_earned = self._calculate_badges(completed_count, current_streak)
        
        # Generate achievements
        achievements = self._generate_achievements(completed_count, current_streak, user_level)
        
        return TutorialGameData(
            user_level=user_level,
            total_points=total_points,
            badges_earned=badges_earned,
            current_streak=current_streak,
            achievements=achievements
        )
    
    def _calculate_streak(self, user_progress: List[UserTutorialProgress]) -> int:
        """Calculate current completion streak."""
        # Sort by completion date
        completed_progress = [p for p in user_progress if p.completed and p.completed_at]
        if not completed_progress:
            return 0
        
        completed_progress.sort(key=lambda x: x.completed_at, reverse=True)
        
        streak = 0
        for progress in completed_progress:
            if progress.completed:
                streak += 1
            else:
                break
        
        return streak
    
    def _calculate_badges(self, completed_count: int, streak: int) -> List[str]:
        """Calculate earned badges based on progress."""
        badges = []
        
        if completed_count >= 1:
            badges.append("first_step")
        if completed_count >= 5:
            badges.append("explorer")
        if completed_count >= 10:
            badges.append("master_learner")
        if streak >= 3:
            badges.append("streak_warrior")
        if streak >= 5:
            badges.append("dedication_champion")
        
        return badges
    
    def _generate_achievements(self, completed_count: int, streak: int, level: int) -> List[Dict[str, Any]]:
        """Generate achievement data."""
        achievements = []
        
        if completed_count >= 1:
            achievements.append({
                "id": "first_step",
                "title": "First Steps",
                "description": "Completed your first tutorial step!",
                "icon": "🎯",
                "unlocked": True
            })
        
        if completed_count >= 5:
            achievements.append({
                "id": "quick_learner",
                "title": "Quick Learner",
                "description": "Completed 5 tutorial steps",
                "icon": "🚀",
                "unlocked": True
            })
        
        if level >= 3:
            achievements.append({
                "id": "level_master",
                "title": "Level Master",
                "description": "Reached level 3 in the tutorial",
                "icon": "👑",
                "unlocked": True
            })
        
        # Add locked achievements
        if completed_count < 10:
            achievements.append({
                "id": "tutorial_master",
                "title": "Tutorial Master",
                "description": "Complete all tutorial steps",
                "icon": "🏆",
                "unlocked": False,
                "progress": f"{completed_count}/10"
            })
        
        return achievements
    
    def mark_tutorial_as_completed(self, user_id: str) -> bool:
        """Mark the entire tutorial as completed for the user."""
        from src.apps.auth.models import User
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        user.tutorial_completed = True
        self.db.commit()
        return True