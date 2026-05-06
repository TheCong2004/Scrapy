import json
import csv
from pathlib import Path

def extract_urls_from_mona_links():
    """
    Trích xuất URLs từ mona_links.json hiện có
    """
    json_path = Path(__file__).parent / 'blog_scraper' / 'mona_links.json'
    
    if not json_path.exists():
        print(f"File not found: {json_path}")
        return []
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        urls = []
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and 'url' in item:
                    urls.append(item['url'])
        
        return urls
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return []

def create_urls_csv(urls=None):
    """
    Tạo file CSV từ URLs để spider có thể đọc
    """
    if urls is None:
        urls = extract_urls_from_mona_links()
    
    if not urls:
        print("No URLs found!")
        return
    
    csv_path = Path(__file__).parent / 'urls.csv'
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['url'])
        for url in urls:
            writer.writerow([url])
    
    print(f"Created {csv_path} with {len(urls)} URLs")
    return urls

def create_urls_json(urls=None):
    """
    Tạo file JSON từ URLs
    """
    if urls is None:
        urls = extract_urls_from_mona_links()
    
    if not urls:
        print("No URLs found!")
        return
    
    json_path = Path(__file__).parent / 'urls_list.json'
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(urls, f, ensure_ascii=False, indent=2)
    
    print(f"Created {json_path} with {len(urls)} URLs")
    return urls

if __name__ == '__main__':
    print("Extracting URLs from mona_links.json...")
    urls = extract_urls_from_mona_links()
    
    if urls:
        print(f"Found {len(urls)} URLs")
        
        # Tạo CSV
        create_urls_csv(urls)
        
        # Tạo JSON
        create_urls_json(urls)
        
        print("\nFirst 5 URLs:")
        for url in urls[:5]:
            print(f"  - {url}")
    else:
        print("No URLs extracted!")
