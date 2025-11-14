#!/usr/bin/env python3
"""
Database migration script to create all tables including tutorial tables.
"""

import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from src.main import app
from src.core.database import engine, Base

def create_tables():
    """Create all database tables."""
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        
        # List all created tables
        print(f"📊 Created {len(Base.metadata.tables)} tables:")
        for table_name in Base.metadata.tables.keys():
            print(f"   - {table_name}")
            
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Creating database tables...")
    success = create_tables()
    
    if success:
        print("\n🎉 Migration completed successfully!")
        print("\n💡 Next steps:")
        print("   1. Run the tutorial initialization script")
        print("   2. Start the FastAPI server")
        print("   3. Test the tutorial endpoints")
    else:
        print("\n💥 Migration failed!")
        sys.exit(1)