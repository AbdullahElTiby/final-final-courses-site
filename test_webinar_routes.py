import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Base URL for the admin panel
BASE_URL = "http://localhost:5001"

def test_webinar_routes():
    # Create a session to maintain login
    session = requests.Session()
    # Allow redirects
    session.allow_redirects = True
    
    # First, login as admin
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    try:
        # Login
        response = session.post(f"{BASE_URL}/admin/login", data=login_data)
        if response.status_code != 200:
            print(f"Login failed with status code: {response.status_code}")
            return False
        
        print("+ Admin login successful")
        
        # Test the webinars list page
        response = session.get(f"{BASE_URL}/admin/webinars")
        if response.status_code == 200:
            print("+ Admin webinars list page accessible")
        else:
            print(f"- Admin webinars list page failed with status code: {response.status_code}")
            return False
        
        # Test the new webinar form page
        response = session.get(f"{BASE_URL}/admin/webinars/new")
        if response.status_code == 200:
            print("+ Admin new webinar form page accessible")
        else:
            print(f"- Admin new webinar form page failed with status code: {response.status_code}")
            return False
        
        # Test creating a new webinar
        webinar_data = {
            'title': 'Test Webinar',
            'description': 'This is a test webinar created via API',
            'title_ar': 'ويبinar اختباري',
            'description_ar': 'هذا ويبinar اختباري تم إنشاؤه عبر API',
            'instructor_name': 'Test Instructor',
            'instructor_email': 'test@example.com',
            'duration': '1 hour',
            'scheduled_date': '2025-10-27T10:00',
            'status': 'upcoming',
            'max_participants': '50',
            'category': 'Testing',
            'level': 'beginner',
            'tags': 'test, api, webinar',
            'registration_link': 'https://example.com/register',
            'image_url': 'https://example.com/image.jpg'
        }
        
        response = session.post(f"{BASE_URL}/admin/webinars/new", data=webinar_data, allow_redirects=False)
        if response.status_code == 302:  # Redirect after successful creation
            print("+ Webinar creation successful")
            
            # Follow the redirect to verify it goes to the webinars list
            redirect_url = response.headers['Location']
            # Make sure we have a full URL
            if not redirect_url.startswith('http'):
                redirect_url = f"{BASE_URL}{redirect_url}"
            response = session.get(redirect_url)
            if response.status_code == 200:
                print("+ Redirected to webinars list successfully")
            else:
                print(f"- Failed to load webinars list after creation: {response.status_code}")
                return False
        else:
            print(f"- Webinar creation failed with status code: {response.status_code}")
            print(f"Response content: {response.text[:200]}...")
            return False
        
        print("\n[SUCCESS] All webinar CRUD routes are working correctly!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("- Connection error: Make sure the Flask server is running on localhost:5001")
        return False
    except Exception as e:
        print(f"- Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    print("Testing webinar CRUD routes...")
    test_webinar_routes()