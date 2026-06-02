#!/usr/bin/env python3
"""Fast: fill zh/ja/ko/de/es/fr/pt placeholders (copy from en) for any missing translations."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
LANGS = ["zh", "ja", "ko", "de", "es", "fr", "pt"]


def fill_recursive(obj):
    if isinstance(obj, dict):
        if "en" in obj:
            for lang in LANGS:
                if lang not in obj:
                    obj[lang] = obj["en"]
        for val in obj.values():
            fill_recursive(val)
    elif isinstance(obj, list):
        for item in obj:
            fill_recursive(item)


def main():
    files = sorted(DATA_DIR.glob("*.json"))
    for f in files:
        with open(f, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        fill_recursive(data)
        with open(f, "w", encoding="utf-8") as fp:
            json.dump(data, fp, ensure_ascii=False, indent=2)
        print(f"  OK: {f.stem}.json")
    print(f"\nDone: {len(files)} files filled")


if __name__ == "__main__":
    main()
