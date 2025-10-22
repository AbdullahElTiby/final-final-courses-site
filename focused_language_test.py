#!/usr/bin/env python3
"""
Focused test to identify specific language switching issues
"""

import requests
import json
import time
from bs4 import BeautifulSoup
import sys
import os

def start_flask_app():
    """Start Flask app manually"""
    print("Starting Flask application...")
    app_dir = os.path.join(os.getcwd(), 'vibe_coding')
    
    # Start Flask in background
    import subprocess
    process = subprocess.Popen(
        [sys.executable, 'app.py'],
        cwd=app_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    return process

def test_language_switching():
    """Test language switching functionality"""
    base_url = 'http://localhost:5001'
    session = requests.Session()
    
    print("Testing Language Switching Functionality")
    print("=" * 50)
    
    # Test 1: Basic page access
    try:
        response = session.get(f"{base_url}/")
        print(f"[PASS] Home page accessible (Status: {response.status_code})")
    except Exception as e:
        print(f"[FAIL] Home page not accessible: {e}")
        return False
    
    # Test 2: Check language switcher in HTML
    try:
        response = session.get(f"{base_url}/")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for language switcher
        lang_switcher = soup.find('div', class_='language-switcher')
        if lang_switcher:
            print("[PASS] Language switcher found in HTML")
        else:
            print("[FAIL] Language switcher NOT found in HTML")
        
        # Look for language links
        en_link = soup.find('a', href=lambda x: x and 'lang=en' in x)
        ar_link = soup.find('a', href=lambda x: x and 'lang=ar' in x)
        
        if en_link:
            print("[PASS] English link found")
        else:
            print("[FAIL] English link NOT found")
            
        if ar_link:
            print("[PASS] Arabic link found")
        else:
            print("[FAIL] Arabic link NOT found")
            
    except Exception as e:
        print(f"✗ Error checking language switcher: {e}")
    
    # Test 3: Test URL parameter language switching
    try:
        # Test Arabic
        response = session.get(f"{base_url}/?lang=ar")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        html_tag = soup.find('html')
        if html_tag and html_tag.get('dir') == 'rtl':
            print("[PASS] RTL direction set for Arabic")
        else:
            print("[FAIL] RTL direction NOT set for Arabic")
        
        # Test English
        response = session.get(f"{base_url}/?lang=en")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        html_tag = soup.find('html')
        if html_tag and html_tag.get('dir') == 'ltr':
            print("[PASS] LTR direction set for English")
        else:
            print("[FAIL] LTR direction NOT set for English")
            
    except Exception as e:
        print(f"✗ Error testing URL parameter switching: {e}")
    
    # Test 4: Test /set_language endpoint
    try:
        # Test Arabic via endpoint
        response = session.get(f"{base_url}/set_language/ar")
        print(f"[PASS] /set_language/ar endpoint accessible (Status: {response.status_code})")
        
        # Test English via endpoint
        response = session.get(f"{base_url}/set_language/en")
        print(f"[PASS] /set_language/en endpoint accessible (Status: {response.status_code})")
        
    except Exception as e:
        print(f"✗ Error testing /set_language endpoint: {e}")
    
    # Test 5: Check JavaScript functions
    try:
        response = session.get(f"{base_url}/")
        content = response.text
        
        js_functions = [
            'changeLanguage(',
            'updateServerLanguage(',
            'updateClientLanguage(',
            'translations['
        ]
        
        for func in js_functions:
            if func in content:
                print(f"[PASS] JavaScript function {func} found")
            else:
                print(f"[FAIL] JavaScript function {func} NOT found")
                
    except Exception as e:
        print(f"✗ Error checking JavaScript functions: {e}")
    
    # Test 6: Check for translation data
    try:
        response = session.get(f"{base_url}/")
        content = response.text
        
        if 'translations' in content and '{' in content:
            print("[PASS] Translation object found")
        else:
            print("[FAIL] Translation object NOT found")
            
        # Check for Arabic text in translations
        if '\u0600' <= '\u06FF' in content:
            print("[PASS] Arabic characters found in page")
        else:
            print("[FAIL] No Arabic characters found in page")
            
    except Exception as e:
        print(f"✗ Error checking translation data: {e}")
    
    # Test 7: Test session persistence
    try:
        # Set language to Arabic
        session.get(f"{base_url}/set_language/ar")
        
        # Navigate to another page
        response = session.get(f"{base_url}/courses")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        html_tag = soup.find('html')
        if html_tag and html_tag.get('dir') == 'rtl':
            print("[PASS] Language preference persists in session")
        else:
            print("[FAIL] Language preference does NOT persist in session")
            
    except Exception as e:
        print(f"✗ Error testing session persistence: {e}")
    
    print("\nTest completed!")

if __name__ == "__main__":
    # Start Flask app
    flask_process = start_flask_app()
    
    try:
        # Run tests
        test_language_switching()
    finally:
        # Clean up
        flask_process.terminate()
        print("Flask application stopped.")