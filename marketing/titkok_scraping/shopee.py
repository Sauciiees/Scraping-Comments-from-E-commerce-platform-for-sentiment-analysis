import requests
import json
import time

product_url = 'https://www.lazada.co.th/products/banobagi-final-sleeping-mask-4-whitening-acne-bio-lacto-caffeine-i3384513740-s12512450001.html'
item_id = '3384513740'  # Extracted from URL's actualItemId parameter

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Referer': product_url,
    'Accept': 'application/json',
}

reviews = []
page = 1
max_retries = 3
max_pages = 10  # Prevent infinite loops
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

    for review in data['model']['items']:
        text = review.get('reviewContent', '').strip()
        if text:  # Only save non-empty reviews
            reviews.append({
                'text': text,
                'rating': review.get('rating', 0),
                'date': review.get('reviewTime', '')
            })
            print(f"Review {len(reviews)}: {text[:50]}... (Rating: {review.get('rating', '?')})")

    # Check if there are more pages
    if len(data['model']['items']) < ratings_per_page:
        print("Reached last page of reviews")
        break
    
    page += 1
    print(f"Moving to page {page}")
    time.sleep(1)  # Be polite

# Save to JSON
with open('lazada_reviews.json', 'w', encoding='utf-8') as f:
    json.dump(reviews, f, ensure_ascii=False, indent=4)

print(f"Saved {len(reviews)} reviews to lazada_reviews.json")