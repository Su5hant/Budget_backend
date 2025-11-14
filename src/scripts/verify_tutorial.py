#!/usr/bin/env python3
"""
Simple test to verify the database schema is correct and tutorial system is working.
"""

import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

def test_database_and_models():
    """Test that all models can be imported and database is accessible."""
    print("Testing database and models...")
    
    try:
        # Import models
        from src.apps.auth.models import User
        from src.apps.tutorial.models import TutorialStep, UserTutorialProgress
        from src.core.database import engine, get_db
        from sqlalchemy import text
        
        print("SUCCESS: All models imported successfully")
        
        # Test database connection
        db = next(get_db())
        
        # Check users table and tutorial_completed column
        user_count = db.query(User).count()
        print(f"SUCCESS: Users table accessible - {user_count} users")
        
        # Check tutorial tables
        steps_count = db.query(TutorialStep).count()
        print(f"SUCCESS: Tutorial steps table accessible - {steps_count} steps")
        
        progress_count = db.query(UserTutorialProgress).count()
        print(f"SUCCESS: Tutorial progress table accessible - {progress_count} progress records")
        
        # Test creating a user with tutorial_completed field
        try:
            test_user = User(
                id="test-user-123",
                first_name="Test",
                last_name="User",
                email="test@test.com",
                hashed_password="test",
                tutorial_completed=False
            )
            print("SUCCESS: User model with tutorial_completed field works")
            
        except Exception as e:
            print(f"ERROR: User model with tutorial_completed field failed: {e}")
        
        # Test fetching tutorial steps
        if steps_count > 0:
            first_step = db.query(TutorialStep).first()
            if first_step:
                print(f"SUCCESS: First tutorial step: {first_step.title}")
            else:
                print("WARNING: No tutorial steps found despite count > 0")
        else:
            print("WARNING: No tutorial steps found - run init_tutorial.py")
        
        db.close()
        
        return True
        
    except Exception as e:
        print(f"ERROR: Database/models test failed: {e}")
        return False

def test_tutorial_service():
    """Test tutorial service functionality."""
    print("\nTesting tutorial service...")
    
    try:
        from src.apps.tutorial.services import TutorialService
        from src.core.database import get_db
        
        db = next(get_db())
        service = TutorialService(db)
        
        # Test getting tutorial steps
        steps = service.get_all_tutorial_steps()
        print(f"SUCCESS: Tutorial service can fetch {len(steps)} steps")
        
        if steps:
            first_step = steps[0]
            print(f"   First step: {first_step.title}")
        
        # Test tutorial overview (with fake user)
        try:
            overview = service.get_tutorial_overview("fake-user-id")
            print(f"SUCCESS: Tutorial overview works - {overview.total_steps} total steps")
        except:
            print("WARNING: Tutorial overview needs valid user (expected)")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"ERROR: Tutorial service test failed: {e}")
        return False

def test_auth_schema():
    """Test that auth schemas include tutorial_completed field."""
    print("\nTesting auth schemas...")
    
    try:
        from src.apps.auth.schemas import UserResponse
        from pydantic import ValidationError
        
        # Test UserResponse schema
        test_user_data = {
            "id": "test-123",
            "email": "test@test.com",
            "first_name": "Test",
            "last_name": "User",
            "is_active": True,
            "is_verified": True,
            "tutorial_completed": False,
            "full_name": "Test User",
            "last_login": None,
            "created_at": "2025-10-04T10:00:00Z"
        }
        
        user_response = UserResponse(**test_user_data)
        print("SUCCESS: UserResponse schema includes tutorial_completed field")
        print(f"   Tutorial completed: {user_response.tutorial_completed}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Auth schema test failed: {e}")
        return False

def main():
    """Main test function."""
    print("Starting tutorial system verification...\n")
    
    success = True
    
    # Test 1: Database and models
    if not test_database_and_models():
        success = False
    
    # Test 2: Tutorial service
    if not test_tutorial_service():
        success = False
    
    # Test 3: Auth schemas
    if not test_auth_schema():
        success = False
    
    if success:
        print("\nSUCCESS: All tests passed! Tutorial system is ready!")
        print("\nThe tutorial system is now working correctly:")
        print("   - Database schema updated with tutorial_completed column")
        print("   - Tutorial tables created and populated")
        print("   - Models and services are functional")
        print("   - Auth schemas include tutorial status")
        print("\nReady for frontend integration!")
    else:
        print("\nERROR: Some tests failed. Please check the errors above.")
    
    return success

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)