#!/usr/bin/env python3
"""Download FH5 car screenshots from IGCD.net for missing vehicle images.

Usage: python download_igcd.py [--dry-run]

Requirements: pip install requests beautifulsoup4 Pillow
"""

import json, os, re, sys, time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
IMAGE_DIR = SCRIPT_DIR / "images" / "vehicles"
CAR_DATA_PATH = SCRIPT_DIR / "js" / "car-data.json"

IGCD_BASE = "https://www.igcd.net"
FH5_GAME_ID = "1000015617"
HEADERS = {"User-Agent": "fh6wiki-screenshot-downloader/1.0"}
TARGET_W, TARGET_H = 1280, 720
DELAY = 2


def load_car_list():
    with open(CAR_DATA_PATH) as f:
        return json.load(f)


def fetch_fh5_vehicles():
    """Parse ALL pages of the FH5 game listing to build {name: vehicle_id} mapping.

    IGCD paginates results; we iterate until an empty page is found.
    """
    vehicles = {}
    page = 1

    while True:
        url = f"{IGCD_BASE}/game.php?id={FH5_GAME_ID}&type=vehicules&page={page}"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        page_count = 0
        for card in soup.select(".card"):
            link = card.select_one("a[href*='vehicle.php?id=']")
            if not link:
                continue
            vid = re.search(r"id=(\d+)", link["href"])
            if not vid:
                continue

            img = link.select_one("img")
            name = img.get("alt", "").strip() if img else ""

            if not name:
                title = card.select_one(".card-title b")
                if title:
                    name = title.get_text(strip=True)

            if not name:
                continue

            vid_int = int(vid.group(1))
            name_lower = name.lower()
            vehicles[name_lower] = vid_int
            no_year = re.sub(r"^\d{4}\s+", "", name_lower)
            if no_year != name_lower:
                vehicles[no_year] = vid_int
            page_count += 1

        if page_count == 0:
            break

        page += 1

    unique_ids = len(set(vehicles.values()))
    print(f"Found {unique_ids} unique vehicles across {page - 1} pages")
    return vehicles


def match_car(car, vehicles):
    """Match our car entry to an IGCD vehicle ID."""
    brand = car.get("brand", "").lower()
    name = car.get("name", "").lower()

    candidates = [name]
    if brand and brand in name:
        candidates.append(name.replace(brand, "").strip())

    for c in candidates:
        if c in vehicles:
            return vehicles[c]

    # Fuzzy: brand + at least 2 model keywords match
    model_keywords = [w for w in name.split() if len(w) > 1]
    for igcd_name, vid in vehicles.items():
        if brand in igcd_name:
            matches = sum(1 for kw in model_keywords if kw in igcd_name)
            if matches >= 2:
                return vid

    return None


def fetch_with_retry(url, max_tries=3):
    """GET with retry on transient errors."""
    for attempt in range(max_tries):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            resp.raise_for_status()
            return resp
        except Exception as e:
            if attempt == max_tries - 1:
                raise
            time.sleep(2 ** attempt)


def get_image_urls(vehicle_id):
    """Extract full-size image URLs from a vehicle page."""
    url = f"{IGCD_BASE}/vehicle.php?id={vehicle_id}"
    resp = fetch_with_retry(url)
    soup = BeautifulSoup(resp.text, "html.parser")

    urls = []
    seen = set()
    for img in soup.select("img"):
        src = img.get("src", "")
        if re.search(r"images\d*/", src) and src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            # Skip logo and cover images
            if "logo" in src.lower() or "covers/" in src.lower():
                continue
            if src not in seen:
                seen.add(src)
                urls.append(urljoin(IGCD_BASE, src))

    return urls


def download_image(img_url, output_base):
    """Download and convert to JPG + WebP at target size."""
    try:
        resp = fetch_with_retry(img_url)
        if resp.status_code != 200:
            return False

        tmp = output_base.with_suffix(".tmp")
        tmp.write_bytes(resp.content)

        img = Image.open(tmp).convert("RGB")
        img = img.resize((TARGET_W, TARGET_H), Image.LANCZOS)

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

    cars = load_car_list()
    print("Fetching FH5 vehicle list from IGCD...")
    vehicles = fetch_fh5_vehicles()

    skipped, downloaded, failed = [], [], []

    for i, car in enumerate(cars):
        slug = car["slug"]
        jpg_path = IMAGE_DIR / f"{slug}.jpg"

        if jpg_path.exists():
            skipped.append(slug)
            continue

        print(f"[{i + 1}/{len(cars)}] {car['name']}")

        vid = match_car(car, vehicles)
        if not vid:
            print(f"    Not matched in IGCD database")
            failed.append(slug)
            continue

        img_urls = get_image_urls(vid)
        if not img_urls:
            print(f"    No images on IGCD page")
            failed.append(slug)
            continue

        if dry_run:
            print(f"    Found {len(img_urls)} image(s), first: {img_urls[0][:80]}...")
            continue

        if download_image(img_urls[0], jpg_path):
            downloaded.append(slug)
        else:
            failed.append(slug)

        time.sleep(DELAY)

    print(f"\n{'=' * 50}")
    print(f"Downloaded: {len(downloaded)}  Skipped: {len(skipped)}  Failed: {len(failed)}")
    if failed:
        missing = SCRIPT_DIR / "missing_igcd.txt"
        missing.write_text("\n".join(failed))
        print(f"Missing list: {missing}")


if __name__ == "__main__":
    main()
