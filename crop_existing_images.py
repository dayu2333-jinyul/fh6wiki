#!/usr/bin/env python3
"""Crop black borders from existing vehicle images.

Usage: python crop_existing_images.py
"""

import os, json
from pathlib import Path
from PIL import Image, ImageChops

SCRIPT_DIR = Path(__file__).resolve().parent
IMAGE_DIR = SCRIPT_DIR / "images" / "vehicles"
CAR_DATA_PATH = SCRIPT_DIR / "js" / "car-data.json"
TARGET_W, TARGET_H = 1280, 720


def autocrop(img):
    """Remove solid black borders from an image."""
    if img.mode != "RGB":
        img = img.convert("RGB")
    bg = Image.new(img.mode, img.size, (0, 0, 0))
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if bbox:
        return img.crop(bbox)
    return img


def save_optimized(img, base_path):
    """Save as JPG and WebP at target size, overwriting existing files."""
    img = img.resize((TARGET_W, TARGET_H), Image.LANCZOS)
    jpg_path = base_path.with_suffix(".jpg")
    webp_path = base_path.with_suffix(".webp")
    img.save(jpg_path, "JPEG", quality=85, optimize=True)
    img.save(webp_path, "WEBP", quality=80)
    jkb = os.path.getsize(jpg_path) // 1024
    wkb = os.path.getsize(webp_path) // 1024
    return f"{jkb}KB jpg + {wkb}KB webp"


def main():
    with open(CAR_DATA_PATH) as f:
        cars = json.load(f)

    cropped = 0
    no_borders = 0
    missing = 0

    for i, car in enumerate(cars):
        slug = car["slug"]
        jpg_path = IMAGE_DIR / f"{slug}.jpg"

        print(f"[{i + 1}/{len(cars)}] {car['name']}")

        if not jpg_path.exists():
            print(f"    MISSING — needs screenshot")
            missing += 1
            continue

        img = Image.open(jpg_path)
        old_size = img.size
        cropped_img = autocrop(img)

        if cropped_img.size != old_size:
            result = save_optimized(cropped_img, jpg_path)
            print(f"    Cropped {old_size} → {cropped_img.size}, {result}")
            cropped += 1
        else:
            save_optimized(img, jpg_path)
            result = save_optimized(img, jpg_path)
            print(f"    No black borders, resized to {TARGET_W}x{TARGET_H}")
            no_borders += 1

    print(f"\n{'=' * 50}")
    print(f"Cropped: {cropped}  No borders: {no_borders}  Missing: {missing}")


if __name__ == "__main__":
    main()
