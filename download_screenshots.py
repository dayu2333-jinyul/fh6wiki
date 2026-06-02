#!/usr/bin/env python3
"""Download Forza Horizon 5 car screenshots from wallhaven.cc for fh6wiki.

Usage: python download_screenshots.py [--dry-run] [--start N] [--count M]

Requirements: pip install requests Pillow
"""

import json, os, sys, time
from pathlib import Path

import requests
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
IMAGE_DIR = SCRIPT_DIR / "images" / "vehicles"
CAR_DATA_PATH = SCRIPT_DIR / "js" / "car-data.json"

WALLHAVEN_API = "https://wallhaven.cc/api/v1/search"
WALLHAVEN_DL = "https://w.wallhaven.cc/full/{path}/wallhaven-{id}.{ext}"
HEADERS = {"User-Agent": "fh6wiki-screenshot-downloader/1.0 (fan wiki image collection)"}

TARGET_WIDTH = 1280
TARGET_HEIGHT = 720
DELAY = 3  # seconds between API calls


def load_car_list():
    with open(CAR_DATA_PATH) as f:
        return json.load(f)


def search_wallhaven(car):
    """Search wallhaven for a Forza Horizon 5 screenshot of this car."""
    brand = car.get("brand", "")
    name = car.get("name", "")
    model = name.replace(brand, "").strip()

    # Broader queries: try exact match first, then fall back to looser terms
    base_queries = [
        f"Forza Horizon 5 {name}",
        f"Forza Horizon 5 {brand}",
        f"Forza {name}",
        f"{name} car wallpaper",
        f"{brand} {model} wallpaper" if model else f"{brand} wallpaper",
    ]

    for query in base_queries:
        try:
            params = {
                "q": query,
                "categories": "010",
                "purity": "100",
                "sorting": "relevance",
                "atleast": "1280x720",
            }
            resp = requests.get(WALLHAVEN_API, params=params, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue

            data = resp.json()
            results = data.get("data", [])
            if not results:
                continue
            return results[0]

        except Exception as e:
            print(f"    Search failed: {e}")
            continue

    return None


def download_image(wallhaven_result, output_base):
    """Download and convert a wallhaven image to JPG + WebP."""
    img_id = wallhaven_result["id"]
    ext = "png" if "png" in wallhaven_result.get("file_type", "") else "jpg"

    path_prefix = img_id[:2]
    url = WALLHAVEN_DL.format(path=path_prefix, id=img_id, ext=ext)

    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            print(f"    HTTP {resp.status_code}")
            return False

        tmp = output_base.with_suffix(".tmp")
        tmp.write_bytes(resp.content)

        img = Image.open(tmp).convert("RGB")
        img = img.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.LANCZOS)

        jpg_path = output_base.with_suffix(".jpg")
        webp_path = output_base.with_suffix(".webp")
        img.save(jpg_path, "JPEG", quality=85, optimize=True)
        img.save(webp_path, "WEBP", quality=80)
        tmp.unlink(missing_ok=True)

        jkb = os.path.getsize(jpg_path) // 1024
        wkb = os.path.getsize(webp_path) // 1024
        print(f"    OK: {jkb}KB jpg + {wkb}KB webp")
        return True

    except Exception as e:
        print(f"    Error: {e}")
        return False


def main():
    dry_run = "--dry-run" in sys.argv
    start = int(sys.argv[sys.argv.index("--start") + 1]) if "--start" in sys.argv else 0
    count = int(sys.argv[sys.argv.index("--count") + 1]) if "--count" in sys.argv else 999

    cars = load_car_list()
    batch = cars[start : start + count]

    if dry_run:
        print("DRY RUN — searching only\n")

    skipped, downloaded, failed = [], [], []

    for i, car in enumerate(batch):
        slug = car["slug"]
        print(f"[{start + i + 1}/{len(cars)}] {car['name']}")

        jpg_path = IMAGE_DIR / f"{slug}.jpg"
        webp_path = IMAGE_DIR / f"{slug}.webp"

        if jpg_path.exists() and webp_path.exists():
            print(f"    Skip (already has images)")
            skipped.append(slug)
            continue

        result = search_wallhaven(car)
        if not result:
            print(f"    Not found on wallhaven")
            failed.append(slug)
            continue

        if dry_run:
            print(f"    Found: {result.get('url')} @ {result.get('resolution')}")
            continue

        if download_image(result, jpg_path):
            downloaded.append(slug)
        else:
            failed.append(slug)

        time.sleep(DELAY)

    print(f"\n{'=' * 50}")
    print(f"Downloaded: {len(downloaded)}  Skipped: {len(skipped)}  Failed: {len(failed)}")
    if failed:
        missing = SCRIPT_DIR / "missing_screenshots.txt"
        missing.write_text("\n".join(failed))
        print(f"Missing list: {missing}")


if __name__ == "__main__":
    main()
