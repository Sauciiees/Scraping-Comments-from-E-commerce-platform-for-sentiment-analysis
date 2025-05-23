import requests
import json
import time
import os

post_url = 'https://www.tiktok.com/@aklareeee/video/7393403402975251730'  # Replace with your new URL
post_id = post_url.split('/')[-1].split('?')[0]  # Extract clean video ID

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36',
    'Referer': 'https://www.tiktok.com/',
    'Accept': '*/*',
    'Accept-Language': 'en-US,en;q=0.9',
}

# Load existing comments if file exists, else start fresh
if os.path.exists('tiktok_comments.json'):
    with open('tiktok_comments.json', 'r', encoding='utf-8') as f:
        comments = json.load(f)
else:
    comments = []

curs = 0
max_retries = 3  # Retry if request fails

def get_comments(post_id, cursor):
    url = f'https://www.tiktok.com/api/comment/list/?aid=1988&aweme_id={post_id}&count=20&cursor={cursor}'

    for _ in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()  # Raise error if HTTP request fails
            return response.json()
        except (requests.RequestException, json.JSONDecodeError) as e:
            print(f"Error fetching comments: {e}")
            time.sleep(2)  # Wait before retrying
    return None

while True:
    data = get_comments(post_id, curs)
    if not data:
        print("Failed to fetch comments after retries.")
        break

    if 'comments' not in data:
        print("No comments found or API changed:", data)
        break

    for comment in data['comments']:
        text = comment.get('text', '')
        if not text:  # Fallback to share_info if text is empty
            text = comment.get('share_info', {}).get('desc', '')
        if text not in comments:  # Avoid duplicates
            comments.append(text)
            print(f"Comment: {text}")

    if data.get('has_more', 0):
        curs += 20
        print(f"Next cursor: {curs}")
        time.sleep(1)  # Avoid rate limits
    else:
        print("No more comments.")
        break

# Save updated comments back to JSON
with open('tiktok_comments.json', 'w', encoding='utf-8') as f:
    json.dump(comments, f, ensure_ascii=False, indent=4)

print(f"Total comments saved: {len(comments)}")