import requests
import json
from bs4 import BeautifulSoup

# Test the article translations
def test_article_translations():
    base_url = "http://127.0.0.1:5001"
    
    # Test English translations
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
    
    print("\nTesting Arabic article translations...")
    # Test Arabic translations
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
                print(f"[+] Found element with data-translate='{element_id}': {element.text.strip()}")
            else:
                print(f"[-] Missing element with data-translate='{element_id}'")
    else:
        print(f"Failed to load Arabic articles page: {response.status_code}")
    
    print("\nTesting article detail page translations...")
    # Test article detail page if there are any articles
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
                        print(f"[+] Found element with data-translate='{element_id}': {element.text.strip()}")
                    else:
                        print(f"[-] Missing element with data-translate='{element_id}'")
            
            # Test Arabic
            response = requests.get(f"{article_url}?lang=ar")
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for element_id in ['tags', 'share_article', 'related_articles', 'back_to_articles', 'author']:
                    element = soup.find(attrs={'data-translate': element_id})
                    if element:
                        print(f"[+] Found element with data-translate='{element_id}': {element.text.strip()}")
                    else:
                        print(f"[-] Missing element with data-translate='{element_id}'")
        else:
            print("No articles found to test detail page")

if __name__ == "__main__":
    test_article_translations()