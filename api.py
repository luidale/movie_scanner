import requests
import os
from PIL import Image
import hashlib

def fetch_movie_data(title, year, api_key):
    params = {'apikey': api_key, 't': title}
    if year:
        params['y'] = year
    try:
        response = requests.get("http://www.omdbapi.com/", params=params)
        if response.status_code == 200:
            data = response.json()
            if data.get('Response') == 'True':
                return data
    except requests.RequestException as e:
        print(f"Error fetching data for {title}: {e}")
    return None

def download_poster(poster_url, movie_path):
    if not poster_url or poster_url == 'N/A':
        return None
    os.makedirs('posters', exist_ok=True)
    # Create safe filename from movie path
    safe_name = os.path.splitext(os.path.basename(movie_path))[0]
    safe_name = "".join(c for c in safe_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    big_path = f"posters/{safe_name}_big.jpg"
    try:
        response = requests.get(poster_url, timeout=10)
        if response.status_code == 200 and 'image' in response.headers.get('content-type', '').lower():
            with open(big_path, 'wb') as f:
                f.write(response.content)
            # Verify it's a valid image
            try:
                img = Image.open(big_path)
                img.verify()  # Check if image is valid
                img.close()
                return big_path
            except Exception as e:
                print(f"Invalid image file: {e}")
                if os.path.exists(big_path):
                    os.remove(big_path)
        else:
            print(f"Invalid content type or status: {response.status_code}, {response.headers.get('content-type')}")
    except Exception as e:
        print(f"Error downloading poster: {e}")
    return None
