import requests
import json
from bs4 import BeautifulSoup

# Test the article and insights translations
def test_all_translations():
    base_url = "http://127.0.0.1:5001"
    
    # Test English translations for Articles
    print("Testing English article translations...")
    response = requests.get(f"{base_url}/articles")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check for translated elements
        elements_to_check = [
            'articles_title',
            'articles_subtitle',
            'no_articles',
            'tags',
            'share_article',
            'related_articles',
            'back_to_articles',
            'author'
        ]
        
        for element_id in elements_to_check:
            element = soup.find(attrs={'data-translate': element_id})
            if element:
                print(f"[+] Found element with data-translate='{element_id}': {element.text.strip()}")
            else:
                print(f"[-] Missing element with data-translate='{element_id}'")
    else:
        print(f"Failed to load articles page: {response.status_code}")
    
    # Test Arabic translations for Articles
    print("\nTesting Arabic article translations...")
    response = requests.get(f"{base_url}/articles?lang=ar")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check for translated elements
        elements_to_check = [
            'articles_title',
            'articles_subtitle',
            'no_articles',
            'tags',
            'share_article',
            'related_articles',
            'back_to_articles',
            'author'
        ]
        
        for element_id in elements_to_check:
            element = soup.find(attrs={'data-translate': element_id})
            if element:
                print(f"[+] Found element with data-translate='{element_id}': {element.text.strip().encode('ascii', 'ignore').decode('ascii')}")
            else:
                print(f"[-] Missing element with data-translate='{element_id}'")
    else:
        print(f"Failed to load Arabic articles page: {response.status_code}")
    
    # Test English translations for Insights
    print("\nTesting English insights translations...")
    response = requests.get(f"{base_url}/insights")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check for translated elements
        elements_to_check = [
            'insights_title',
            'insights_subtitle',
            'featured',
            'read_more',
            'no_insights',
            'no_insights_desc'
        ]
        
        for element_id in elements_to_check:
            element = soup.find(attrs={'data-translate': element_id})
            if element:
                print(f"[+] Found element with data-translate='{element_id}': {element.text.strip().encode('ascii', 'ignore').decode('ascii')}")
            else:
                print(f"[-] Missing element with data-translate='{element_id}'")
    else:
        print(f"Failed to load insights page: {response.status_code}")
    
    # Test Arabic translations for Insights
    print("\nTesting Arabic insights translations...")
    response = requests.get(f"{base_url}/insights?lang=ar")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check for translated elements
        elements_to_check = [
            'insights_title',
            'insights_subtitle',
            'featured',
            'read_more',
            'no_insights',
            'no_insights_desc'
        ]
        
        for element_id in elements_to_check:
            element = soup.find(attrs={'data-translate': element_id})
            if element:
                print(f"[+] Found element with data-translate='{element_id}': {element.text.strip().encode('ascii', 'ignore').decode('ascii')}")
            else:
                print(f"[-] Missing element with data-translate='{element_id}'")
    else:
        print(f"Failed to load Arabic insights page: {response.status_code}")
    
    # Test article detail page translations if there are any articles
    print("\nTesting article detail page translations...")
    response = requests.get(f"{base_url}/articles")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        article_links = soup.find_all('a', href=lambda x: x and '/article/' in x)
        
        if article_links:
            article_url = base_url + article_links[0]['href']
            print(f"Testing article detail page: {article_url}")
            
            # Test English
            response = requests.get(article_url)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for element_id in ['tags', 'share_article', 'related_articles', 'back_to_articles', 'author']:
                    element = soup.find(attrs={'data-translate': element_id})
                    if element:
                        print(f"[+] Found element with data-translate='{element_id}': {element.text.strip().encode('ascii', 'ignore').decode('ascii')}")
                    else:
                        print(f"[-] Missing element with data-translate='{element_id}'")
            
            # Test Arabic
            response = requests.get(f"{article_url}?lang=ar")
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for element_id in ['tags', 'share_article', 'related_articles', 'back_to_articles', 'author']:
                    element = soup.find(attrs={'data-translate': element_id})
                    if element:
                        print(f"[+] Found element with data-translate='{element_id}': {element.text.strip().encode('ascii', 'ignore').decode('ascii')}")
                    else:
                        print(f"[-] Missing element with data-translate='{element_id}'")
        else:
            print("No articles found to test detail page")
    
    # Test insight detail modal translations if there are any insights
    print("\nTesting insight detail modal translations...")
    response = requests.get(f"{base_url}/insights")
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        insight_cards = soup.find_all(class_='insight-card')
        
        if insight_cards:
            # We can't easily test the modal since it requires JavaScript, but we can check if the insight data exists
            print(f"[+] Found {len(insight_cards)} insight cards, modal data should be available")
        else:
            print("No insights found to test modal")

if __name__ == "__main__":
    test_all_translations()