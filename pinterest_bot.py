import os
import json
import random
import requests
import xml.etree.ElementTree as ET
import re
from html import unescape

RSS_URL = "https://antiatlasdev-apps.blogspot.com/feeds/posts/default?alt=rss"
HISTORY_FILE = "pinterest_used_articles.json"
ACCESS_TOKEN = os.environ.get("PINTEREST_ACCESS_TOKEN")
BOARD_ID = os.environ.get("PINTEREST_BOARD_ID")

def get_articles():
    try:
        response = requests.get(RSS_URL, timeout=15)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        articles = []
        ns = {'media': 'http://search.yahoo.com/mrss/'}
        
        for item in root.findall("./channel/item"):
            title = item.findtext("title", default="").strip()
            link = item.findtext("link", default="").strip()
            desc_html = item.findtext("description", default="")
            
            desc_text = re.sub(r'<[^>]+>', '', unescape(desc_html or ""))
            desc_text = " ".join(desc_text.split())[:200]
            
            image_url = None
            media_thumb = item.find("media:thumbnail", ns)
            if media_thumb is not None:
                image_url = media_thumb.get("url")
                
            if title and link and image_url:
                articles.append({"title": title, "link": link, "image": image_url, "desc": desc_text})
        return articles
    except Exception as e:
        print("RSS error:", e)
        return []

def load_history():
    if not os.path.exists(HISTORY_FILE): return []
    try:
        with open(HISTORY_FILE, "r") as f: return json.load(f)
    except: return []

def save_history(history):
    with open(HISTORY_FILE, "w") as f: json.dump(history, f, indent=2)

def create_pin(article):
    if not ACCESS_TOKEN or not BOARD_ID:
        raise RuntimeError("Pinterest secrets are missing.")

    url = "https://api.pinterest.com/v5/pins"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "board_id": BOARD_ID,
        "title": article["title"][:100],
        "description": article["desc"] + " Read more: " + article["link"],
        "link": article["link"],
        "media_source": {
            "source_type": "image_url",
            "url": article["image"]
        }
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        if response.status_code in (200, 201):
            print(f"✅ Published to Pinterest: {article['title']}")
            return True
        else:
            print(f"❌ Pinterest Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"Request error: {e}")
        return False

if __name__ == "__main__":
    print("AntiAtlasDev Pinterest Bot")
    
    articles = get_articles()
    if not articles: raise SystemExit("No articles found.")
    
    history = load_history()
    new_article = next((a for a in articles if a["link"] not in history), None)
    
    if new_article:
        print("Found NEW article. Creating Pin...")
        if create_pin(new_article):
            history.append(new_article["link"])
            save_history(history)
    else:
        print("No new articles to publish.")
