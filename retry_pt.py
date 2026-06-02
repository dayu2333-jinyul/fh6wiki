#!/usr/bin/env python3
"""Retry failed pt translations with delay to avoid rate limiting."""
import json, time
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"


def collect_pt_fallbacks():
    files = sorted(DATA_DIR.glob("*.json"))
    fallbacks = set()
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _find_fb(data, fallbacks)
    return fallbacks


def _find_fb(obj, bag):
    if isinstance(obj, dict):
        if "en" in obj and "pt" in obj and obj["pt"] == obj["en"]:
            bag.add(obj["en"])
        for v in obj.values():
            _find_fb(v, bag)
    elif isinstance(obj, list):
        for item in obj:
            _find_fb(item, bag)


def apply_pt(tmap):
    files = sorted(DATA_DIR.glob("*.json"))
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _patch(data, tmap)
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  Applied to {len(files)} files")


def _patch(obj, tmap):
    if isinstance(obj, dict):
        if "en" in obj and obj["en"] in tmap:
            obj["pt"] = tmap[obj["en"]]
        for v in obj.values():
            _patch(v, tmap)
    elif isinstance(obj, list):
        for item in obj:
            _patch(item, tmap)


def main():
    texts = sorted(collect_pt_fallbacks())
    print(f"Found {len(texts)} pt fallback strings to retry")

    translator = GoogleTranslator(source="en", target="pt")
    tmap = {}
    success = 0
    failed = 0

    for i, t in enumerate(texts):
        try:
            result = translator.translate(t)
            if result and result != t:
                tmap[t] = result
                success += 1
            else:
                failed += 1
        except Exception:
            failed += 1

        if (i + 1) % 50 == 0:
            print(f"  pt retry: {i+1}/{len(texts)} | ok={success} fail={failed}")

        if (i + 1) % 5 == 0:
            time.sleep(0.35)

    print(f"\n  pt retry result: {success} fixed, {failed} still failed")
    print(f"  Applying {len(tmap)} fixes...")
    apply_pt(tmap)
    print("Done")


if __name__ == "__main__":
    main()
