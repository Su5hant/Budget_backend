#!/usr/bin/env python3
"""
Database migration script to add tutorial_completed column to existing users table.
"""

import sys
import os
import sqlite3

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from src.core.database import engine
from sqlalchemy import text

def add_tutorial_completed_column():
    """Add tutorial_completed column to users table if it doesn't exist."""
    try:
        # Connect to the database
        with engine.connect() as connection:
            # Check if column already exists
            result = connection.execute(text("PRAGMA table_info(users)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'tutorial_completed' in columns:
                print("✅ tutorial_completed column already exists in users table")
                return True
            
            # Add the column
            print("🔧 Adding tutorial_completed column to users table...")
            connection.execute(text(
                "ALTER TABLE users ADD COLUMN tutorial_completed BOOLEAN DEFAULT FALSE NOT NULL"
            ))
            connection.commit()
            
            # Verify the column was added
            result = connection.execute(text("PRAGMA table_info(users)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'tutorial_completed' in columns:
                print("✅ Successfully added tutorial_completed column to users table")
                
                # Update all existing users to have tutorial_completed = False
                result = connection.execute(text(
                    "UPDATE users SET tutorial_completed = FALSE WHERE tutorial_completed IS NULL"
                ))
                connection.commit()
                
                updated_count = result.rowcount
                print(f"✅ Updated {updated_count} existing users with tutorial_completed = FALSE")
                
                return True
            else:
                print("❌ Failed to add tutorial_completed column")
                return False
                
    except Exception as e:
        print(f"❌ Error adding tutorial_completed column: {e}")
        return False

def verify_database_schema():
    """Verify that all required tables and columns exist."""
    try:
        with engine.connect() as connection:
            # Check users table
            result = connection.execute(text("PRAGMA table_info(users)"))
            user_columns = [row[1] for row in result.fetchall()]
            
            required_user_columns = [
                'id', 'first_name', 'last_name', 'email', 'hashed_password',
                'is_active', 'is_verified', 'refresh_token', 'tutorial_completed',
                'last_login', 'created_at'
            ]
            
            missing_columns = []
            for col in required_user_columns:
                if col not in user_columns:
                    missing_columns.append(col)
            
            if missing_columns:
                print(f"❌ Missing columns in users table: {missing_columns}")
                return False
            
            # Check if tutorial tables exist
            result = connection.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('tutorial_steps', 'user_tutorial_progress')"
            ))
            tutorial_tables = [row[0] for row in result.fetchall()]
            
            required_tutorial_tables = ['tutorial_steps', 'user_tutorial_progress']
            missing_tables = []
            for table in required_tutorial_tables:
                if table not in tutorial_tables:
                    missing_tables.append(table)
            
            if missing_tables:
                print(f"❌ Missing tutorial tables: {missing_tables}")
                return False
            
            print("✅ All required tables and columns exist")
            print(f"📊 User columns: {len(user_columns)}")
            print(f"📊 Tutorial tables: {len(tutorial_tables)}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error verifying database schema: {e}")
        return False

def main():
    """Main migration function."""
    print("🚀 Starting database migration for tutorial system...")
    
    # Step 1: Add tutorial_completed column to users table
    if not add_tutorial_completed_column():
        print("💥 Failed to add tutorial_completed column")
        return False
    
    # Step 2: Create tutorial tables (this should already be done by main.py)
    print("🔧 Ensuring tutorial tables exist...")
    from src.main import app  # This will create all tables
    from src.core.database import Base
    Base.metadata.create_all(bind=engine)
    print("✅ Tutorial tables created/verified")
    
    # Step 3: Verify complete schema
    if not verify_database_schema():
        print("💥 Database schema verification failed")
        return False
    
    print("\n🎉 Database migration completed successfully!")
    print("\n💡 Next steps:")
    print("   1. Restart the FastAPI server")
    print("   2. Test the tutorial endpoints")
    print("   3. Verify login response includes tutorial_completed field")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)