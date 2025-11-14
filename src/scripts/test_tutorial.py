#!/usr/bin/env python3
"""
Test script to verify the tutorial system is working correctly.
"""

import requests
import json
import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

BASE_URL = "http://localhost:8000"

def test_tutorial_endpoints():
    """Test tutorial endpoints without authentication (should return 401)."""
    print("🧪 Testing tutorial endpoints...")
    
    endpoints = [
        "/tutorial/overview",
        "/tutorial/game-data", 
        "/tutorial/steps"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code == 401:
                print(f"✅ {endpoint} - Returns 401 (authentication required) as expected")
            else:
                print(f"❌ {endpoint} - Unexpected status code: {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint} - Error: {e}")

def test_auth_endpoints():
    """Test that auth endpoints are working."""
    print("\n🔐 Testing auth endpoints...")
    
    # Test registration endpoint
    try:
        test_user = {
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "password": "testpassword123",
            "confirm_password": "testpassword123"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register", json=test_user)
        if response.status_code in [200, 400]:  # 200 for success, 400 if user already exists
            print("✅ Registration endpoint is accessible")
            if response.status_code == 200:
                result = response.json()
                print(f"   📧 Registration message: {result.get('message', 'Success')}")
        else:
            print(f"❌ Registration endpoint error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Registration endpoint error: {e}")

def test_server_health():
    """Test that the server is running and responsive."""
    print("🏥 Testing server health...")
    
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Server is running: {result.get('message', 'Unknown')}")
            print(f"   📊 Version: {result.get('version', 'Unknown')}")
        else:
            print(f"❌ Server health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Server connection error: {e}")

def test_database_schema():
    """Test database schema by checking if we can import models."""
    print("\n🗄️ Testing database schema...")
    
    try:
        from src.apps.auth.models import User
        from src.apps.tutorial.models import TutorialStep, UserTutorialProgress
        from src.core.database import engine
        from sqlalchemy import text
        
        with engine.connect() as connection:
            # Check users table
            result = connection.execute(text("SELECT COUNT(*) FROM users"))
            user_count = result.scalar()
            print(f"✅ Users table accessible - {user_count} users")
            
            # Check tutorial_steps table
            result = connection.execute(text("SELECT COUNT(*) FROM tutorial_steps"))
            steps_count = result.scalar()
            print(f"✅ Tutorial steps table accessible - {steps_count} steps")
            
            # Check user_tutorial_progress table
            result = connection.execute(text("SELECT COUNT(*) FROM user_tutorial_progress"))
            progress_count = result.scalar()
            print(f"✅ Tutorial progress table accessible - {progress_count} progress records")
            
            # Check if tutorial_completed column exists
            result = connection.execute(text("PRAGMA table_info(users)"))
            columns = [row[1] for row in result.fetchall()]
            if 'tutorial_completed' in columns:
                print("✅ tutorial_completed column exists in users table")
            else:
                print("❌ tutorial_completed column missing from users table")
        
    except Exception as e:
        print(f"❌ Database schema error: {e}")

def main():
    """Main test function."""
    print("🚀 Starting tutorial system tests...\n")
    
    # Test 1: Server health
    test_server_health()
    
    # Test 2: Database schema
    test_database_schema()
    
    # Test 3: Auth endpoints
    test_auth_endpoints()
    
    # Test 4: Tutorial endpoints
    test_tutorial_endpoints()
    
    print("\n🎉 Tutorial system tests completed!")
    print("\n💡 Tutorial system is ready for use:")
    print("   1. Register/login a new user")
    print("   2. Check user.tutorial_completed field in login response")
    print("   3. If false, show tutorial to the user")
    print("   4. Use tutorial endpoints to guide user through features")

if __name__ == "__main__":
    main()