import os
import json
import requests
from pathlib import Path
from dotenv import load_dotenv
from apify_client import ApifyClient

# 1. Load API token
load_dotenv()
API_TOKEN = os.getenv("APIFY_TOKEN")

if not API_TOKEN:
    raise ValueError("APIFY_TOKEN is missing from .env file")

# 2. Project folders
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = BASE_DIR / "images"
VIDEOS_DIR = BASE_DIR / "videos"

for folder in [DATA_DIR, IMAGES_DIR, VIDEOS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# 3. Connect to Apify
client = ApifyClient(API_TOKEN)

# 4. Scrape Alfa Instagram posts
actor_id = "nologin/instagram-scraper"

run_input = {
    "directUrls": ["https://www.instagram.com/alfa.telecom/"],
    "resultsType": "posts",
    "resultsLimit": 15
}

print("Starting Apify scraping...")

run = client.actor(actor_id).call(run_input=run_input)

if not run:
    raise RuntimeError("Apify actor did not return a successful run.")

# 5. Retrieve dataset
items = list(client.dataset(run.default_dataset_id).iterate_items())

# 6. Save raw data
json_path = DATA_DIR / "alfa_posts.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(items, file, ensure_ascii=False, indent=4)

print(f"Collected {len(items)} posts.")

# 7. Download media
def download_file(url, folder, filename):
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()

        path = folder / filename
        path.write_bytes(response.content)

        print(f"Downloaded: {filename}")
        return True

    except Exception as error:
        print(f"Download failed: {error}")
        return False


image_count = 0
video_count = 0

for post_index, post in enumerate(items, start=1):

    # Main image
    image_url = post.get("displayUrl") or post.get("imageUrl")

    if image_url and isinstance(image_url, str):
        image_count += 1
        download_file(
            image_url,
            IMAGES_DIR,
            f"alfa_image_{image_count}.jpg"
        )

    # Video
    video_url = post.get("videoUrl")

    if video_url and isinstance(video_url, str):
        video_count += 1

        extension = ".mp4"
        download_file(
            video_url,
            VIDEOS_DIR,
            f"alfa_video_{video_count}{extension}"
        )

print("\nData collection completed!")
print(f"Posts: {len(items)}")
print(f"Images downloaded: {image_count}")
print(f"Videos downloaded: {video_count}")
print(f"Raw dataset saved at: {json_path}")