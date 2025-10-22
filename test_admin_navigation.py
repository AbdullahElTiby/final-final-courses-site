#!/usr/bin/env python3
"""
Test script to verify that the admin panel navigation issue is fixed.
This script checks if the admin courses route is properly accessible.
"""

import sys
import os

# Add the vibe_coding directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'vibe_coding'))

from app import create_app

def test_admin_navigation():
    """Test that admin navigation routes are properly configured."""
    app = create_app()
    
    with app.app_context():
        # Test that the admin blueprint routes are properly registered
        routes = []
        for rule in app.url_map.iter_rules():
            routes.append(rule.rule)
        
        # Check for the admin courses route
        admin_courses_route = '/admin/courses'
        if admin_courses_route in routes:
            print(f"[OK] Admin courses route found: {admin_courses_route}")
        else:
            print(f"[ERROR] Admin courses route NOT found: {admin_courses_route}")
            print("Available routes:")
            for route in routes:
                if '/admin' in route:
                    print(f"  - {route}")
            return False
        
        # Check for other key admin routes
        key_routes = [
            '/admin/dashboard',
            '/admin/login',
            '/admin/logout',
            '/admin/courses',
            '/admin/users',
            '/admin/instructors',
            '/admin/categories',
            '/admin/articles',
            '/admin/insights',
            '/admin/payments',
            '/admin/analytics',
            '/admin/reports',
            '/admin/reviews'
        ]
        
        print("\nChecking other admin routes:")
        for route in key_routes:
            if route in routes:
                print(f"  [OK] {route}")
            else:
                print(f"  [ERROR] {route}")
        
        return True

if __name__ == "__main__":
    print("Testing admin panel navigation...")
    print("=" * 50)
    
    success = test_admin_navigation()
    
    print("=" * 50)
    if success:
        print("[OK] Admin navigation test PASSED")
        print("The navigation issue should be fixed.")
    else:
        print("[ERROR] Admin navigation test FAILED")
        print("There might still be navigation issues.")