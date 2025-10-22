#!/usr/bin/env python3
"""
Comprehensive test script for language switching functionality
Tests both client-side and server-side language switching implementation
"""

import requests
import json
import time
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import sys

class LanguageSwitchingTest:
    def __init__(self, base_url='http://localhost:5001'):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        self.current_language = 'en'
        
    def log_test(self, test_name, passed, details=""):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        self.test_results.append({
            'test': test_name,
            'status': status,
            'details': details
        })
        print(f"[{status}] {test_name}")
        if details:
            print(f"    Details: {details}")
    
    def start_flask_app(self):
        """Start the Flask application"""
        print("Starting Flask application...")
        import subprocess
        import os
        
        # Change to the vibe_coding directory
        app_dir = os.path.join(os.getcwd(), 'vibe_coding')
        
        try:
            # Start Flask app in background
            self.flask_process = subprocess.Popen(
                [sys.executable, 'app.py'],
                cwd=app_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for app to start
            time.sleep(3)
            
            # Check if app is running
            try:
                response = self.session.get(self.base_url)
                if response.status_code == 200:
                    self.log_test("Flask Application Startup", True, "App started successfully")
                    return True
                else:
                    self.log_test("Flask Application Startup", False, f"App returned status {response.status_code}")
                    return False
            except requests.exceptions.ConnectionError:
                self.log_test("Flask Application Startup", False, "Could not connect to Flask app")
                return False
                
        except Exception as e:
            self.log_test("Flask Application Startup", False, f"Error starting app: {str(e)}")
            return False
    
    def test_basic_page_access(self):
        """Test basic access to main pages"""
        pages = [
            ('/', 'Home Page'),
            ('/courses', 'Courses Page'),
            ('/about', 'About Page'),
            ('/contact', 'Contact Page')
        ]
        
        for page_path, page_name in pages:
            try:
                response = self.session.get(urljoin(self.base_url, page_path))
                if response.status_code == 200:
                    self.log_test(f"Page Access - {page_name}", True, f"Status: {response.status_code}")
                else:
                    self.log_test(f"Page Access - {page_name}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"Page Access - {page_name}", False, f"Error: {str(e)}")
    
    def test_language_switcher_presence(self):
        """Test if language switcher is present in pages"""
        pages = ['/', '/courses', '/about']
        
        for page_path in pages:
            try:
                response = self.session.get(urljoin(self.base_url, page_path))
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Check for language switcher elements
                    lang_switcher = soup.find('div', class_='language-switcher')
                    en_link = soup.find('a', href=lambda x: x and 'lang=en' in x)
                    ar_link = soup.find('a', href=lambda x: x and 'lang=ar' in x)
                    
                    if lang_switcher:
                        self.log_test(f"Language Switcher - {page_path}", True, "Language switcher found")
                    else:
                        self.log_test(f"Language Switcher - {page_path}", False, "Language switcher not found")
                    
                    if en_link and ar_link:
                        self.log_test(f"Language Links - {page_path}", True, "Both EN and AR links found")
                    else:
                        self.log_test(f"Language Links - {page_path}", False, "Missing language links")
                        
            except Exception as e:
                self.log_test(f"Language Switcher Test - {page_path}", False, f"Error: {str(e)}")
    
    def test_server_side_language_switching(self):
        """Test server-side language switching via URL parameters"""
        pages = ['/', '/courses', '/about']
        
        for page_path in pages:
            # Test switching to Arabic
            try:
                response = self.session.get(urljoin(self.base_url, f"{page_path}?lang=ar"))
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Check for Arabic content indicators
                    html_tag = soup.find('html')
                    if html_tag and html_tag.get('dir') == 'rtl':
                        self.log_test(f"Server-side AR Switch - {page_path}", True, "RTL direction set")
                    else:
                        self.log_test(f"Server-side AR Switch - {page_path}", False, "RTL direction not set")
                    
                    # Check for Arabic text content
                    arabic_text = soup.find(text=re.compile(r'[\u0600-\u06FF]'))
                    if arabic_text:
                        self.log_test(f"Arabic Content - {page_path}", True, "Arabic text found")
                    else:
                        self.log_test(f"Arabic Content - {page_path}", False, "No Arabic text found")
                        
                else:
                    self.log_test(f"Server-side AR Switch - {page_path}", False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"Server-side AR Switch - {page_path}", False, f"Error: {str(e)}")
            
            # Test switching back to English
            try:
                response = self.session.get(urljoin(self.base_url, f"{page_path}?lang=en"))
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    html_tag = soup.find('html')
                    if html_tag and html_tag.get('dir') == 'ltr':
                        self.log_test(f"Server-side EN Switch - {page_path}", True, "LTR direction set")
                    else:
                        self.log_test(f"Server-side EN Switch - {page_path}", False, "LTR direction not set")
                        
                else:
                    self.log_test(f"Server-side EN Switch - {page_path}", False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"Server-side EN Switch - {page_path}", False, f"Error: {str(e)}")
    
    def test_javascript_language_functions(self):
        """Test if JavaScript language switching functions are present"""
        try:
            response = self.session.get(urljoin(self.base_url, '/'))
            if response.status_code == 200:
                content = response.text
                
                # Check for key JavaScript functions
                js_functions = [
                    'changeLanguage(',
                    'updateServerLanguage(',
                    'updateClientLanguage(',
                    'translations[',
                    'fetchTranslatedContent('
                ]
                
                for func in js_functions:
                    if func in content:
                        self.log_test(f"JavaScript Function - {func}", True, "Function found")
                    else:
                        self.log_test(f"JavaScript Function - {func}", False, "Function not found")
                        
                # Check for translation object
                if 'translations' in content and '{' in content:
                    self.log_test("Translation Object", True, "Translation object found")
                else:
                    self.log_test("Translation Object", False, "Translation object not found")
                    
            else:
                self.log_test("JavaScript Functions Test", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("JavaScript Functions Test", False, f"Error: {str(e)}")
    
    def test_ajax_endpoints(self):
        """Test AJAX endpoints for language switching"""
        # Test language change endpoint
        try:
            response = self.session.post(
                urljoin(self.base_url, '/change-language'),
                json={'language': 'ar'},
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    if 'success' in data and data['success']:
                        self.log_test("AJAX Language Change", True, "Language change successful")
                    else:
                        self.log_test("AJAX Language Change", False, f"API returned error: {data}")
                except json.JSONDecodeError:
                    self.log_test("AJAX Language Change", False, "Invalid JSON response")
            else:
                self.log_test("AJAX Language Change", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("AJAX Language Change", False, f"Error: {str(e)}")
    
    def test_dynamic_content_translation(self):
        """Test dynamic content translation for courses"""
        try:
            # Get courses page in English
            response_en = self.session.get(urljoin(self.base_url, '/courses?lang=en'))
            if response_en.status_code == 200:
                soup_en = BeautifulSoup(response_en.text, 'html.parser')
                
                # Get courses page in Arabic
                response_ar = self.session.get(urljoin(self.base_url, '/courses?lang=ar'))
                if response_ar.status_code == 200:
                    soup_ar = BeautifulSoup(response_ar.text, 'html.parser')
                    
                    # Compare course titles
                    course_titles_en = soup_en.find_all('h3', class_='course-title')
                    course_titles_ar = soup_ar.find_all('h3', class_='course-title')
                    
                    if len(course_titles_en) > 0 and len(course_titles_ar) > 0:
                        self.log_test("Dynamic Course Translation", True, 
                                    f"Found {len(course_titles_en)} EN and {len(course_titles_ar)} AR titles")
                        
                        # Check if titles are actually different
                        en_text = course_titles_en[0].get_text().strip()
                        ar_text = course_titles_ar[0].get_text().strip()
                        
                        if en_text != ar_text:
                            self.log_test("Course Title Translation", True, 
                                        f"EN: '{en_text}' vs AR: '{ar_text}'")
                        else:
                            self.log_test("Course Title Translation", False, 
                                        "Titles are identical - no translation")
                    else:
                        self.log_test("Dynamic Course Translation", False, "No course titles found")
                        
                else:
                    self.log_test("Dynamic Course Translation", False, 
                                f"Arabic page status: {response_ar.status_code}")
            else:
                self.log_test("Dynamic Course Translation", False, 
                            f"English page status: {response_en.status_code}")
                
        except Exception as e:
            self.log_test("Dynamic Course Translation", False, f"Error: {str(e)}")
    
    def test_session_persistence(self):
        """Test if language preference persists in session"""
        try:
            # Set language to Arabic
            response1 = self.session.get(urljoin(self.base_url, '/?lang=ar'))
            
            # Navigate to another page without language parameter
            response2 = self.session.get(urljoin(self.base_url, '/courses'))
            
            if response2.status_code == 200:
                soup = BeautifulSoup(response2.text, 'html.parser')
                html_tag = soup.find('html')
                
                if html_tag and html_tag.get('dir') == 'rtl':
                    self.log_test("Session Persistence", True, "Language preference persisted")
                else:
                    self.log_test("Session Persistence", False, "Language preference not persisted")
            else:
                self.log_test("Session Persistence", False, f"Status: {response2.status_code}")
                
        except Exception as e:
            self.log_test("Session Persistence", False, f"Error: {str(e)}")
    
    def test_error_handling(self):
        """Test error handling for invalid language codes"""
        try:
            response = self.session.get(urljoin(self.base_url, '/?lang=invalid'))
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                html_tag = soup.find('html')
                
                # Should default to English/LTR for invalid language
                if html_tag and html_tag.get('dir') == 'ltr':
                    self.log_test("Error Handling - Invalid Language", True, "Defaulted to English")
                else:
                    self.log_test("Error Handling - Invalid Language", False, "Did not default correctly")
            else:
                self.log_test("Error Handling - Invalid Language", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Error Handling - Invalid Language", False, f"Error: {str(e)}")
    
    def test_css_rtl_support(self):
        """Test RTL CSS support"""
        try:
            response = self.session.get(urljoin(self.base_url, '/?lang=ar'))
            if response.status_code == 200:
                content = response.text
                
                # Check for RTL CSS classes and styles
                rtl_indicators = [
                    'direction: rtl',
                    'text-align: right',
                    'margin-right',
                    'padding-right',
                    'border-right'
                ]
                
                rtl_found = 0
                for indicator in rtl_indicators:
                    if indicator in content:
                        rtl_found += 1
                
                if rtl_found > 0:
                    self.log_test("RTL CSS Support", True, f"Found {rtl_found} RTL indicators")
                else:
                    self.log_test("RTL CSS Support", False, "No RTL CSS found")
                    
            else:
                self.log_test("RTL CSS Support", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("RTL CSS Support", False, f"Error: {str(e)}")
    
    def run_all_tests(self):
        """Run all tests"""
        print("=" * 60)
        print("COMPREHENSIVE LANGUAGE SWITCHING TEST")
        print("=" * 60)
        
        # Start Flask app
        if not self.start_flask_app():
            print("Failed to start Flask application. Exiting.")
            return False
        
        print("\nRunning tests...\n")
        
        # Run all test methods
        test_methods = [
            self.test_basic_page_access,
            self.test_language_switcher_presence,
            self.test_server_side_language_switching,
            self.test_javascript_language_functions,
            self.test_ajax_endpoints,
            self.test_dynamic_content_translation,
            self.test_session_persistence,
            self.test_error_handling,
            self.test_css_rtl_support
        ]
        
        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                self.log_test(f"Test Method - {test_method.__name__}", False, f"Method error: {str(e)}")
            print()
        
        # Generate report
        self.generate_report()
        
        # Clean up
        self.cleanup()
        
        return True
    
    def generate_report(self):
        """Generate test report"""
        print("=" * 60)
        print("TEST REPORT")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['status'] == 'PASS')
        failed = sum(1 for result in self.test_results if result['status'] == 'FAIL')
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {(passed/total*100):.1f}%")
        
        print("\nFailed Tests:")
        for result in self.test_results:
            if result['status'] == 'FAIL':
                print(f"  - {result['test']}: {result['details']}")
        
        # Save detailed report to file
        with open('language_test_report.txt', 'w', encoding='utf-8') as f:
            f.write("LANGUAGE SWITCHING TEST REPORT\n")
            f.write("=" * 40 + "\n\n")
            
            for result in self.test_results:
                f.write(f"[{result['status']}] {result['test']}\n")
                if result['details']:
                    f.write(f"    Details: {result['details']}\n")
                f.write("\n")
            
            f.write(f"\nSUMMARY:\n")
            f.write(f"Total: {total}, Passed: {passed}, Failed: {failed}\n")
            f.write(f"Success Rate: {(passed/total*100):.1f}%\n")
        
        print(f"\nDetailed report saved to: language_test_report.txt")
    
    def cleanup(self):
        """Clean up resources"""
        if hasattr(self, 'flask_process'):
            try:
                self.flask_process.terminate()
                self.flask_process.wait(timeout=5)
                print("Flask application stopped.")
            except:
                try:
                    self.flask_process.kill()
                    print("Flask application force killed.")
                except:
                    pass

if __name__ == "__main__":
    tester = LanguageSwitchingTest()
    tester.run_all_tests()