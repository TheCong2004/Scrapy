import json
import requests
from datetime import datetime, UTC
from pathlib import Path

# === CONFIG ===
STRAPI_URL = "https://mona-strapi.onrender.com"  # Base URL (không kèm /api)
API_TOKEN = "aab149e2696564ed387397b597dedcc31e182bb00186faed2baf9a364b30a36e75678de73290a9b4e732b403d1f0b5ca83d8a5ca9ce074af10b842980b94f64e17dc27e29286af5b2e0b1ac1f67f91ca2ee0ed478c6a27dc863c3f92c56627bce3c739b278a483d181ac89b037e05dbd7cc8c83ccc88193145dde918509805fa"
# Strapi REST route (plural) cho collection "phongthuyso"
COLLECTION_ROUTE = "phongthuysos"
# Single-type fallback route (không plural, dùng PUT nếu là single type)
SINGLE_ROUTE = "phongthuyso"
INPUT_JSON = Path("blog_scraper/output_data.json")  # File scrape

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

START_FROM = 0 # Đổi thành 4448 nếu muốn upload từ bài 4448

def load_items(path: Path):
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        print(f"❌ Không đọc được {path}: {exc}")
        return []

def upload_item(item: dict):
    payload = {
        "data": {
            "title": item.get("title", ""),
            "slug": item.get("slug", ""),
            "description": item.get("description", ""),
            "content": item.get("content", ""),
            "author": item.get("author", "Unknown"),
            "url": item.get("url", ""),
            "image_urls": item.get("image_urls", []),
            # Field bạn tạo tên "publishedA" (theo ảnh). Nếu bạn dùng publishedAt mặc định của Strapi, đổi lại key này.
            "publishedA": datetime.now(UTC).isoformat(),
        }
    }
    try:
        # Try collection (POST)
        resp = requests.post(
            f"{STRAPI_URL}/api/{COLLECTION_ROUTE}",
            headers=HEADERS,
            json=payload,
            timeout=15,
        )
        if resp.status_code in (200, 201):
            rid = resp.json().get("data", {}).get("id")
            return True, rid
        # If 404/405, try single-type via PUT
        if resp.status_code in (404, 405):
            resp2 = requests.put(
                f"{STRAPI_URL}/api/{SINGLE_ROUTE}",
                headers=HEADERS,
                json=payload,
                timeout=15,
            )
            if resp2.status_code in (200, 201):
                rid = resp2.json().get("data", {}).get("id")
                return True, rid
            return False, f"{resp.status_code}: {resp.text[:200]} | single: {resp2.status_code}: {resp2.text[:200]}"
        return False, f"{resp.status_code}: {resp.text[:200]}"
    except Exception as exc:
        return False, str(exc)

def main():
    items = load_items(INPUT_JSON)
    if not items:
        return

    total = len(items)
    ok = 0
    fail = 0
    for idx, item in enumerate(items, 1):
        if idx < START_FROM:
            continue
        success, info = upload_item(item)
        title = item.get("title", "")[:60]
        if success:
            ok += 1
            print(f"✅ [{idx}/{total}] {title} (id={info})")
        else:
            fail += 1
            print(f"❌ [{idx}/{total}] {title} -> {info}")
    print("\n-----")
    print(f"Hoàn tất: {ok} thành công, {fail} lỗi / {total} bài")

if __name__ == "__main__":
    main()
