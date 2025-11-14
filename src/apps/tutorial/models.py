from sqlalchemy import Column, String, Integer, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from src.core.database import Base

class TutorialStep(Base):
    __tablename__ = "tutorial_steps"
    
    id = Column(String, primary_key=True, index=True)
    step_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    target_element = Column(String(100), nullable=True)  # CSS selector for highlighting
    position = Column(String(20), default="bottom", nullable=False)  # tooltip position
    action_type = Column(String(50), nullable=False)  # 'click', 'input', 'navigation', 'info'
    action_data = Column(JSON, nullable=True)  # Additional action configuration
    content = Column(Text, nullable=True)  # Rich content for the step
    image_url = Column(String(500), nullable=True)  # Tutorial image/gif
    is_interactive = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user_progress = relationship("UserTutorialProgress", back_populates="step", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TutorialStep(step={self.step_number}, title='{self.title}')>"

class UserTutorialProgress(Base):
    __tablename__ = "user_tutorial_progress"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    step_id = Column(String, ForeignKey("tutorial_steps.id", ondelete="CASCADE"), nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    attempts = Column(Integer, default=0, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="tutorial_progress")
    step = relationship("TutorialStep", back_populates="user_progress")
    
    def __repr__(self):
        return f"<UserTutorialProgress(user_id='{self.user_id}', completed={self.completed})>"