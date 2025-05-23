import requests
import json
import time
import os

product_url = 'https://www.lazada.co.th/products/tcl-18580-btu-inverter-tac-xal18ch_non-install-0-10-i5555936683-s23635351923.html'
item_id = '4979664657'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Referer': product_url,
    'Accept': 'application/json',
}

reviews = []
file_path = 'lazada_reviews.json'

# Load existing reviews if file exists
if os.path.exists(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            reviews = json.load(f)
        except json.JSONDecodeError:
            reviews = []

# For checking duplicate content
existing_texts = set(review['text'] for review in reviews)

page = 1
max_retries = 3
max_pages = 10
ratings_per_page = 20

def get_reviews(item_id, page):
    url = f'https://my.lazada.co.th/pdp/review/getReviewList?itemId={item_id}&pageSize={ratings_per_page}&pageNumber={page}&filter=0&sort=0'
    for _ in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, json.JSONDecodeError) as e:
            print(f"Error fetching reviews (Page {page}): {e}")
            time.sleep(2)
    return None

while page <= max_pages:
    data = get_reviews(item_id, page)
    if not data:
        print(f"Stopping after failed attempts at page {page}")
        break

    if 'model' not in data or 'items' not in data['model']:
        print("No reviews found or API structure changed")
        break

    new_count = 0
    for review in data['model']['items']:
        text = review.get('reviewContent', '').strip()
        if text and text not in existing_texts:
            reviews.append({
                'text': text,
                'rating': review.get('rating', 0),
                'date': review.get('reviewTime', '')
            })
            existing_texts.add(text)
            new_count += 1
            print(f"Review {len(reviews)}: {text[:50]}... (Rating: {review.get('rating', '?')})")

    if new_count == 0:
        print("No new reviews on this page.")
    if len(data['model']['items']) < ratings_per_page:
        print("Reached last page of reviews")
        break

    page += 1
    print(f"Moving to page {page}")
    time.sleep(1)

# Save merged reviews to file
with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(reviews, f, ensure_ascii=False, indent=4)

print(f"Saved {len(reviews)} total reviews to {file_path}")
