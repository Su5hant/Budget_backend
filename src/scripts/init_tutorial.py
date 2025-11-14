"""
Database initialization script for tutorial system.
This script creates default tutorial steps and migrates the database.
"""

import uuid
import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy.orm import Session
from src.core.database import engine, get_db
from src.apps.tutorial.models import TutorialStep

def create_default_tutorial_steps():
    """Create default tutorial steps for the budget app."""
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Welcome to Budget Tracker! 🎉",
            "description": "Let's start your journey to better financial management! This tutorial will guide you through all the features.",
            "target_element": ".welcome-container",
            "position": "center",
            "action_type": "info",
            "action_data": {"auto_advance": True, "delay": 3000},
            "content": "Welcome! Ready to take control of your finances? This interactive tutorial will show you how to use all the powerful features of Budget Tracker.",
            "image_url": "/images/tutorial/welcome.gif",
            "is_interactive": True
        },
        {
            "step_number": 2,
            "title": "Create Your First Budget Category 💰",
            "description": "Categories help you organize your spending. Let's create one for 'Groceries'!",
            "target_element": "#add-category-btn",
            "position": "bottom",
            "action_type": "click",
            "action_data": {"highlight": True, "pulse": True},
            "content": "Click the 'Add Category' button to create your first budget category. We'll start with something everyone needs - groceries!",
            "image_url": "/images/tutorial/add-category.gif",
            "is_interactive": True
        },
        {
            "step_number": 3,
            "title": "Set Your Budget Limit 🎯",
            "description": "Set a monthly budget limit for your groceries. Try $300 for now!",
            "target_element": "#budget-amount-input",
            "position": "right",
            "action_type": "input",
            "action_data": {"placeholder": "300", "value": "300", "validate": True},
            "content": "Setting budget limits helps you stay on track. Enter a realistic amount you want to spend on groceries each month.",
            "image_url": "/images/tutorial/set-budget.gif",
            "is_interactive": True
        },
        {
            "step_number": 4,
            "title": "Choose a Color & Icon 🎨",
            "description": "Make your category visually appealing! Pick a green color and a grocery cart icon.",
            "target_element": ".category-customization",
            "position": "top",
            "action_type": "click",
            "action_data": {"multi_step": True, "elements": [".color-picker", ".icon-selector"]},
            "content": "Visual cues make it easier to identify your categories at a glance. Choose colors and icons that make sense to you!",
            "image_url": "/images/tutorial/customize-category.gif",
            "is_interactive": True
        },
        {
            "step_number": 5,
            "title": "Add Your First Expense 🧾",
            "description": "Now let's track some spending! Add a grocery expense of $45.",
            "target_element": "#add-expense-btn",
            "position": "bottom",
            "action_type": "click",
            "action_data": {"highlight": True, "next_action": "form_fill"},
            "content": "Time to log your first expense! This is where you'll track all your purchases to see where your money goes.",
            "image_url": "/images/tutorial/add-expense.gif",
            "is_interactive": True
        },
        {
            "step_number": 6,
            "title": "Fill Expense Details 📝",
            "description": "Add details: Amount ($45), Description (Whole Foods shopping), and today's date.",
            "target_element": ".expense-form",
            "position": "left",
            "action_type": "input",
            "action_data": {
                "multi_field": True,
                "fields": {
                    "amount": "45",
                    "description": "Whole Foods shopping",
                    "date": "today"
                }
            },
            "content": "Good expense descriptions help you remember what you bought. Be specific but concise!",
            "image_url": "/images/tutorial/expense-form.gif",
            "is_interactive": True
        },
        {
            "step_number": 7,
            "title": "View Your Budget Progress 📊",
            "description": "Check out your spending progress! See how much you have left in your grocery budget.",
            "target_element": ".budget-progress",
            "position": "top",
            "action_type": "navigation",
            "action_data": {"route": "/dashboard", "highlight": ".progress-bar"},
            "content": "Your progress bar shows how much of your budget you've used. Green means you're doing great, yellow means caution, and red means you're over budget!",
            "image_url": "/images/tutorial/budget-progress.gif",
            "is_interactive": True
        },
        {
            "step_number": 8,
            "title": "Explore Your Reports 📈",
            "description": "Get insights into your spending patterns with beautiful charts and reports.",
            "target_element": "#reports-nav",
            "position": "bottom",
            "action_type": "navigation",
            "action_data": {"route": "/reports", "demo_data": True},
            "content": "Reports help you understand your spending habits over time. Look for trends and opportunities to save!",
            "image_url": "/images/tutorial/reports.gif",
            "is_interactive": True
        },
        {
            "step_number": 9,
            "title": "Set Up Budget Alerts 🔔",
            "description": "Get notified when you're close to your budget limits. Never overspend again!",
            "target_element": ".notifications-settings",
            "position": "right",
            "action_type": "click",
            "action_data": {"setting": "budget_alerts", "value": True},
            "content": "Smart alerts help you stay within budget. You can customize when and how you want to be notified.",
            "image_url": "/images/tutorial/alerts.gif",
            "is_interactive": True
        },
        {
            "step_number": 10,
            "title": "Congratulations! You're Ready! 🏆",
            "description": "You've mastered the basics! Now you can confidently manage your budget like a pro.",
            "target_element": ".completion-celebration",
            "position": "center",
            "action_type": "info",
            "action_data": {"celebration": True, "confetti": True, "auto_advance": False},
            "content": "Amazing work! You're now equipped with all the tools you need to take control of your finances. Remember, good budgeting is a habit - keep tracking and you'll see great results!",
            "image_url": "/images/tutorial/celebration.gif",
            "is_interactive": False
        }
    ]
    
    db = next(get_db())
    
    try:
        # Import the main app to ensure all models are loaded
        from src.main import app
        
        # Check if tutorial steps already exist
        existing_steps = db.query(TutorialStep).count()
        if existing_steps > 0:
            print(f"Tutorial steps already exist ({existing_steps} found). Skipping creation.")
            return
        
        # Create tutorial steps
        for step_data in tutorial_steps:
            tutorial_step = TutorialStep(
                id=str(uuid.uuid4()),
                **step_data
            )
            db.add(tutorial_step)
        
        db.commit()
        print(f"Created {len(tutorial_steps)} tutorial steps successfully!")
        
        # Display created steps
        print("\nCreated Tutorial Steps:")
        for i, step in enumerate(tutorial_steps, 1):
            print(f"{i}. {step['title']}")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating tutorial steps: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Initializing tutorial system...")
    create_default_tutorial_steps()
    print("Tutorial system initialization complete!")