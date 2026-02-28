import requests
import json
import os
import time
from datetime import datetime, timedelta

# Configurations
USER_AGENT = "macos:com.antigravity.redditfetcher:v1.0.0 (by /u/juliocesar)"
OUTPUT_FILE = ".tmp/top_reddit_posts.json"

# We use the search endpoint across Reddit, filtering by time="week" and sort="new" as a baseline to get recent ones,
# but the instruction says "100 most recent posts ... and then extract the 5 posts with highest engagement".
# It's better to get the 100 most recent from the past week and sort them in Python.

def fetch_reddit_search(query):
    url = f"https://www.reddit.com/search.json"
    params = {
        "q": query,
        "sort": "new",
        "t": "week",
        "limit": 100
    }
    headers = {"User-Agent": USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        print(f"HTTPError fetching {query}: {e}")
        return None
    except Exception as e:
        print(f"Error fetching {query}: {e}")
        return None

def fetch_subreddit_new(subreddit):
    url = f"https://www.reddit.com/r/{subreddit}/new.json"
    params = {"limit": 100}
    headers = {"User-Agent": USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching r/{subreddit}: {e}")
        return None

def process_posts(data_json):
    if not data_json or "data" not in data_json or "children" not in data_json["data"]:
        return []
    
    posts = []
    one_week_ago = datetime.now() - timedelta(days=7)
    
    for child in data_json["data"]["children"]:
        post = child["data"]
        
        # Check if within the last week
        post_time = datetime.fromtimestamp(post.get("created_utc", 0))
        if post_time < one_week_ago:
            continue
            
        posts.append({
            "title": post.get("title"),
            "subreddit": post.get("subreddit_name_prefixed"),
            "score": post.get("score", 0),
            "num_comments": post.get("num_comments", 0),
            "url": post.get("url"),
            "created_utc": post.get("created_utc"),
            "engagement": post.get("score", 0) + post.get("num_comments", 0)
        })
    
    return posts

def main():
    queries = ["automação", "bot", "automation"]
    subreddits = ["n8n", "flow"]
    
    top_posts_per_topic = {}

    print("Fetching data from Subreddits...")
    for sub in subreddits:
        print(f" - r/{sub}")
        data = fetch_subreddit_new(sub)
        posts = process_posts(data)
        
        unique = list({p["url"]: p for p in posts}.values())
        sorted_posts = sorted(unique, key=lambda x: x["engagement"], reverse=True)
        top_posts_per_topic[f"r/{sub}"] = sorted_posts[:5]
        time.sleep(1) # Be nice to Reddit API
        
    print("Fetching data from Search Terms...")
    for query in queries:
        print(f" - query: {query}")
        data = fetch_reddit_search(query)
        posts = process_posts(data)
        
        unique = list({p["url"]: p for p in posts}.values())
        sorted_posts = sorted(unique, key=lambda x: x["engagement"], reverse=True)
        top_posts_per_topic[f"search:{query}"] = sorted_posts[:5]
        time.sleep(1)
        
    os.makedirs(".tmp", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(top_posts_per_topic, f, indent=4, ensure_ascii=False)
        
    print("\n=== TOP 5 POSTS (PAST WEEK) BY ENGAGEMENT PER TOPIC ===")
    for topic, posts in top_posts_per_topic.items():
        print(f"\n--- {topic.upper()} ---")
        if not posts:
            print("   No posts found in the past week.")
        for idx, post in enumerate(posts, 1):
            title = post["title"][:80] + "..." if len(post["title"]) > 80 else post["title"]
            print(f"{idx}. [{post['subreddit']}] {title}")
            print(f"   Engagement: {post['engagement']} (Score: {post['score']}, Comments: {post['num_comments']})")
            print(f"   URL: {post['url']}")
        
    print(f"\nResults saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
