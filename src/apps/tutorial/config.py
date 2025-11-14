# Tutorial Configuration
# This file contains configuration for the game-like tutorial system

TUTORIAL_CONFIG = {
    # Gamification settings
    "POINTS_PER_STEP": 10,
    "BONUS_POINTS_FOR_COMPLETION": 50,
    "STREAK_BONUS_MULTIPLIER": 1.5,
    
    # Level system
    "STEPS_PER_LEVEL": 3,
    "MAX_LEVEL": 10,
    
    # Badge system
    "BADGES": {
        "first_step": {
            "name": "First Steps",
            "description": "Completed your first tutorial step",
            "icon": "🎯",
            "requirement": "complete_step",
            "threshold": 1
        },
        "explorer": {
            "name": "Explorer", 
            "description": "Completed 5 tutorial steps",
            "icon": "🚀",
            "requirement": "complete_steps",
            "threshold": 5
        },
        "master_learner": {
            "name": "Master Learner",
            "description": "Completed all tutorial steps",
            "icon": "🏆",
            "requirement": "complete_tutorial",
            "threshold": 10
        },
        "streak_warrior": {
            "name": "Streak Warrior",
            "description": "Completed 3 steps in a row",
            "icon": "⚡",
            "requirement": "streak",
            "threshold": 3
        },
        "dedication_champion": {
            "name": "Dedication Champion",
            "description": "Completed 5 steps in a row",
            "icon": "💎",
            "requirement": "streak", 
            "threshold": 5
        }
    },
    
    # Achievement system
    "ACHIEVEMENTS": {
        "quick_start": {
            "title": "Quick Start",
            "description": "Completed first 3 steps within 5 minutes",
            "icon": "⚡",
            "points": 25
        },
        "perfectionist": {
            "title": "Perfectionist",
            "description": "Completed all steps without skipping",
            "icon": "💯",
            "points": 100
        },
        "comeback_kid": {
            "title": "Comeback Kid",
            "description": "Restarted and completed tutorial",
            "icon": "🔄",
            "points": 30
        }
    },
    
    # UI/UX settings
    "ANIMATION_DURATION": 300,
    "TOOLTIP_DELAY": 500,
    "AUTO_ADVANCE_DELAY": 3000,
    "CELEBRATION_DURATION": 2000,
    
    # Tutorial behavior
    "ALLOW_SKIP": True,
    "ALLOW_RESTART": True,
    "SAVE_PROGRESS": True,
    "SHOW_PROGRESS_BAR": True,
    "SHOW_STEP_COUNTER": True,
    
    # API settings
    "TUTORIAL_API_PREFIX": "/api/v1/tutorial",
    "MAX_ATTEMPTS_PER_STEP": 5,
    "SESSION_TIMEOUT_MINUTES": 30
}

# Tutorial step types and their configurations
STEP_TYPES = {
    "info": {
        "description": "Information step with no interaction required",
        "auto_advance": True,
        "requires_action": False
    },
    "click": {
        "description": "Requires user to click on a specific element",
        "auto_advance": False,
        "requires_action": True,
        "validation": "element_click"
    },
    "input": {
        "description": "Requires user to input data into a form field",
        "auto_advance": False,
        "requires_action": True,
        "validation": "input_value"
    },
    "navigation": {
        "description": "Requires user to navigate to a specific page/route",
        "auto_advance": False,
        "requires_action": True,
        "validation": "route_change"
    },
    "wait": {
        "description": "Wait for a specific condition or time delay",
        "auto_advance": True,
        "requires_action": False,
        "validation": "condition_met"
    }
}

# Celebration messages for different milestones
CELEBRATION_MESSAGES = {
    1: "🎉 Great start! You're on your way to mastering budget management!",
    3: "🚀 You're getting the hang of this! Keep going!",
    5: "⭐ Awesome progress! You've unlocked the Explorer badge!",
    7: "💪 You're a quick learner! Almost there!",
    10: "🏆 Tutorial Master! You've completed everything!"
}

# Error messages for tutorial failures
ERROR_MESSAGES = {
    "step_not_found": "Tutorial step not found. Please refresh and try again.",
    "invalid_action": "That action isn't correct for this step. Try again!",
    "network_error": "Connection issue. Please check your internet and try again.",
    "session_expired": "Your tutorial session has expired. Starting fresh!",
    "max_attempts": "Don't worry! You can skip this step or restart the tutorial."
}

# Tutorial themes/modes
TUTORIAL_THEMES = {
    "default": {
        "primary_color": "#4F46E5",
        "success_color": "#10B981", 
        "warning_color": "#F59E0B",
        "error_color": "#EF4444",
        "background": "#FFFFFF",
        "text": "#1F2937"
    },
    "dark": {
        "primary_color": "#6366F1",
        "success_color": "#34D399",
        "warning_color": "#FBBF24", 
        "error_color": "#F87171",
        "background": "#1F2937",
        "text": "#F9FAFB"
    }
}