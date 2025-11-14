#!/usr/bin/env python3
"""
Test script to validate BudgetCategoryCreate schema handles partial data correctly.
"""

import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from src.apps.budget.schemas import BudgetCategoryCreate
from decimal import Decimal

def test_schema_validation():
    """Test that the schema correctly handles frontend data."""
    
    # Test case 1: Frontend data (partial)
    frontend_data = {
        "name": "Boka",
        "budget_amount": 1000,
        "color": "#3b82f6"
    }
    
    try:
        # This should work - missing optional fields should be None
        category = BudgetCategoryCreate(**frontend_data)
        print("✓ Schema validation passed for frontend data")
        print(f"  name: {category.name}")
        print(f"  budget_amount: {category.budget_amount}")
        print(f"  color: {category.color}")
        print(f"  description: {category.description}")
        print(f"  icon: {category.icon}")
        
        # Verify optional fields are None when not provided
        assert category.description is None, "description should be None"
        assert category.icon is None, "icon should be None"
        assert category.color == "#3B82F6", f"color should be preserved, got {category.color}"
        
        print("✓ All assertions passed")
        
    except Exception as e:
        print(f"✗ Schema validation failed: {e}")
        return False
    
    # Test case 2: Complete data
    complete_data = {
        "name": "Test Category",
        "budget_amount": 500.50,
        "color": "#ff0000",
        "description": "Test description",
        "icon": "test-icon"
    }
    
    try:
        category2 = BudgetCategoryCreate(**complete_data)
        print("✓ Schema validation passed for complete data")
        print(f"  All fields present: {all([
            category2.name,
            category2.budget_amount,
            category2.color,
            category2.description,
            category2.icon
        ])}")
        
    except Exception as e:
        print(f"✗ Complete data validation failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("Testing BudgetCategoryCreate schema validation...")
    print("=" * 50)
    
    success = test_schema_validation()
    
    if success:
        print("\n🎉 All tests passed!")
        print("The schema correctly handles partial frontend data.")
    else:
        print("\n💥 Tests failed!")
        sys.exit(1)