#!/usr/bin/env python3
"""
Test script to verify that the URL generation in the admin base template works correctly.
"""

import sys
import os

# Add the vibe_coding directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'vibe_coding'))

from app import create_app
from flask import url_for

def test_template_urls():
    """Test that URL generation works correctly for admin routes."""
    app = create_app()
    
    with app.test_request_context('/admin/dashboard'):
        # Test URL generation for admin routes
        try:
            courses_url = url_for('admin.admin_courses')
            print(f"[OK] admin.admin_courses URL: {courses_url}")
        except Exception as e:
            print(f"[ERROR] Failed to generate admin.admin_courses URL: {e}")
            return False
        
        try:
            dashboard_url = url_for('admin.admin_dashboard')
            print(f"[OK] admin.admin_dashboard URL: {dashboard_url}")
        except Exception as e:
            print(f"[ERROR] Failed to generate admin.admin_dashboard URL: {e}")
            return False
        
        try:
            users_url = url_for('admin.admin_users')
            print(f"[OK] admin.admin_users URL: {users_url}")
        except Exception as e:
            print(f"[ERROR] Failed to generate admin.admin_users URL: {e}")
            return False
        
        # Test a few more key routes
        key_routes = [
            'admin.admin_categories',
            'admin.admin_articles',
            'admin.admin_insights',
            'admin.admin_instructors',
            'admin.admin_payments',
            'admin.admin_analytics',
            'admin.admin_reports',
            'admin.admin_reviews',
            'admin.admin_logout'
        ]
        
        print("\nTesting other admin route URLs:")
        for route in key_routes:
            try:
                url = url_for(route)
                print(f"  [OK] {route}: {url}")
            except Exception as e:
                print(f"  [ERROR] {route}: {e}")
                return False
        
        return True

if __name__ == "__main__":
    print("Testing template URL generation...")
    print("=" * 50)
    
    success = test_template_urls()
    
    print("=" * 50)
    if success:
        print("[OK] Template URL generation test PASSED")
        print("The navigation links in the admin template should work correctly.")
    else:
        print("[ERROR] Template URL generation test FAILED")
        print("There might still be issues with navigation links.")