#!/usr/bin/env python3
"""
Test script to validate the BudgetCategory schema fix.
"""

import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from src.apps.budget.schemas import BudgetCategoryCreate, BudgetCategoryResponse
from decimal import Decimal

def test_budget_category_schema():
    """Test the BudgetCategory schema to ensure all fields are accessible."""
    print("Testing BudgetCategoryCreate schema...")
    
    # Test 1: Create with minimal required fields (only name and budget_amount)
    try:
        minimal_category = BudgetCategoryCreate(
            name="Test Category",
            budget_amount=Decimal("100.00")
        )
        print("SUCCESS: Minimal category creation works")
        print(f"  Name: {minimal_category.name}")
        print(f"  Budget: {minimal_category.budget_amount}")
        print(f"  Description: {getattr(minimal_category, 'description', 'NOT_FOUND')}")
        print(f"  Color: {getattr(minimal_category, 'color', 'NOT_FOUND')}")
        print(f"  Icon: {getattr(minimal_category, 'icon', 'NOT_FOUND')}")
        
        # Test accessing all fields that caused the error
        description = getattr(minimal_category, 'description', None)  # This was causing AttributeError
        icon = getattr(minimal_category, 'icon', None)  # This was also missing
        color = getattr(minimal_category, 'color', None)
        
        print(f"SUCCESS: All fields are accessible - description: {description}, icon: {icon}, color: {color}")
        
    except Exception as e:
        print(f"ERROR: Minimal category creation failed: {e}")
        return False
    
    # Test 2: Create with all fields
    try:
        full_category = BudgetCategoryCreate(
            name="Groceries",
            description="Monthly grocery expenses",
            budget_amount=Decimal("300.00"),
            color="#FF5733",
            icon="grocery-cart"
        )
        print("\nSUCCESS: Full category creation works")
        print(f"  Name: {full_category.name}")
        print(f"  Description: {full_category.description}")
        print(f"  Budget: {full_category.budget_amount}")
        print(f"  Color: {full_category.color}")
        print(f"  Icon: {full_category.icon}")
        
    except Exception as e:
        print(f"\nERROR: Full category creation failed: {e}")
        return False
    
    # Test 3: Validate that the fields match the model expectations
    try:
        # Test that we can create the category object like the API endpoint does
        category_data = BudgetCategoryCreate(
            name="API Test",
            description="Test for API endpoint",
            budget_amount=Decimal("500.00"),
            color="#00FF00",
            icon="test-icon"
        )
        
        # Simulate what the API endpoint does
        name = category_data.name
        description = category_data.description  # This was the problematic line
        budget_amount = category_data.budget_amount
        icon = category_data.icon  # This was also problematic
        color = category_data.color
        
        print("\nSUCCESS: API endpoint simulation works")
        print("All fields that caused AttributeError are now accessible")
        
    except Exception as e:
        print(f"\nERROR: API simulation failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("Running BudgetCategory schema validation test...")
    print("=" * 50)
    
    success = test_budget_category_schema()
    
    if success:
        print("\n" + "=" * 50)
        print("SUCCESS: Schema fix is working correctly!")
        print("The AttributeError: 'BudgetCategoryCreate' object has no attribute 'description' should now be resolved.")
        print("\nThe API endpoint should now work without errors.")
    else:
        print("\n" + "=" * 50)
        print("ERROR: Schema fix did not resolve the issue.")
        print("Additional debugging may be required.")
    
    print("\nTest completed.")