#!/usr/bin/env python3
"""
Test script to verify the insight CRUD endpoints
"""
import requests
import json
import sys

# Fix Unicode output for Windows
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

BASE_URL = "http://localhost:5001"
LOGIN_URL = f"{BASE_URL}/admin/login"
INSIGHTS_URL = f"{BASE_URL}/admin/insights"
NEW_INSIGHT_URL = f"{BASE_URL}/admin/insights/new"

# Start a session to maintain login
session = requests.Session()

# Login
login_data = {
    "username": "admin",
    "password": "admin123"
}

print("Testing admin login...")
response = session.post(LOGIN_URL, data=login_data)
if response.status_code in [302, 200]:  # Redirect after successful login or already logged in
    print("✓ Login successful")
else:
    print(f"✗ Login failed with status code: {response.status_code}")
    print(f"Response content: {response.text[:200]}")
    exit(1)

# Test insights list page
print("\nTesting insights list page...")
response = session.get(INSIGHTS_URL)
if response.status_code == 200:
    print("✓ Insights list page loads successfully")
else:
    print(f"✗ Insights list page failed with status code: {response.status_code}")

# Test new insight form
print("\nTesting new insight form...")
response = session.get(NEW_INSIGHT_URL)
if response.status_code == 200:
    print("✓ New insight form loads successfully")
else:
    print(f"✗ New insight form failed with status code: {response.status_code}")

# Test creating a new insight
print("\nTesting insight creation...")
insight_data = {
    "title_en": "Test Insight",
    "title_ar": "اختبار البصيرة",
    "content_en": "This is a test insight content in English.",
    "content_ar": "هذا محتوى اختبار البصيرة باللغة العربية.",
    "excerpt_en": "Test excerpt",
    "excerpt_ar": "مقتطف اختبار",
    "author": "Test Author",
    "category": "Technology",
    "tags": "test, python, tutorial",
    "status": "draft",
    "reading_time": "5"
}

response = session.post(NEW_INSIGHT_URL, data=insight_data, allow_redirects=False)
if response.status_code == 302:  # Redirect after successful creation
    print("✓ Insight creation successful")
    
    # Follow redirect to verify it goes to insights list
    redirect_response = session.get(f"{BASE_URL}/admin/insights")
    if redirect_response.status_code == 200:
        print("✓ Redirect to insights list successful")
        
        # Test editing an insight (we need to get an insight ID first)
        print("\nTesting insight edit...")
        # Get the insights list to find an insight ID
        insights_response = session.get(INSIGHTS_URL)
        if insights_response.status_code == 200:
            # Simple way to find an insight ID - look for edit links
            content = insights_response.text
            import re
            edit_links = re.findall(r'/admin/insights/(\d+)/edit', content)
            
            # Debug: print part of the content to see what's there
            print(f"Debug: Found {len(edit_links)} edit links")
            if not edit_links:
                # Check if there are any insights at all
                if "No insights found" in content:
                    print("Debug: No insights in database")
                else:
                    # Look for any insight IDs in the content
                    insight_ids = re.findall(r'/admin/insights/(\d+)', content)
                    print(f"Debug: Found insight IDs: {insight_ids}")
                    print("Debug: Content snippet:", content[:500])
            
            if edit_links:
                insight_id = edit_links[0]
                edit_url = f"{BASE_URL}/admin/insights/{insight_id}/edit"
                
                # Test GET edit form
                edit_form_response = session.get(edit_url)
                if edit_form_response.status_code == 200:
                    print("✓ Edit form loads successfully")
                    
                    # Test POST update
                    updated_data = insight_data.copy()
                    updated_data['title_en'] = "Updated Test Insight"
                    update_response = session.post(edit_url, data=updated_data, allow_redirects=False)
                    if update_response.status_code == 302:
                        print("✓ Insight update successful")
                    else:
                        print(f"✗ Insight update failed with status code: {update_response.status_code}")
                else:
                    print(f"✗ Edit form failed with status code: {edit_form_response.status_code}")
                
                # Test delete
                print("\nTesting insight delete...")
                delete_url = f"{BASE_URL}/admin/insights/{insight_id}/delete"
                delete_response = session.post(delete_url, allow_redirects=False)
                if delete_response.status_code == 302:
                    print("✓ Insight deletion successful")
                else:
                    print(f"✗ Insight deletion failed with status code: {delete_response.status_code}")
            else:
                print("✗ No insights found to edit/delete")
        else:
            print(f"✗ Failed to get insights list with status code: {insights_response.status_code}")
    else:
        print(f"✗ Redirect to insights list failed with status code: {redirect_response.status_code}")
else:
    print(f"✗ Insight creation failed with status code: {response.status_code}")
    print(f"Response content: {response.text[:500]}")

print("\nAll tests completed!")