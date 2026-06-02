#!/usr/bin/env python3
"""Re-translate pt fallback strings in data/*.json with rate-limit-friendly delays."""
import json, time
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"


def collect_pt_fallbacks():
    """Collect all unique en strings where pt == en across all data files."""
    unique_en = set()
    for fp in sorted(DATA_DIR.glob("*.json")):
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _find_fb(data, unique_en)
    return unique_en


def _find_fb(obj, bag):
    if isinstance(obj, dict):
        if "en" in obj and "pt" in obj and obj["pt"] == obj["en"]:
            bag.add(obj["en"])
        for v in obj.values():
            _find_fb(v, bag)
    elif isinstance(obj, list):
        for item in obj:
            _find_fb(item, bag)


def apply_translations(tmap):
    """Apply pt translations to all data files."""
    files = sorted(DATA_DIR.glob("*.json"))
    applied = 0
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        count = _patch(data, tmap)
        if count > 0:
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        applied += count
    print(f"  Applied {applied} translations across {len(files)} files")


def _patch(obj, tmap):
    count = 0
    if isinstance(obj, dict):
        if "en" in obj and obj["en"] in tmap:
            obj["pt"] = tmap[obj["en"]]
            count += 1
        for v in obj.values():
            count += _patch(v, tmap)
    elif isinstance(obj, list):
        for item in obj:
            count += _patch(item, tmap)
    return count


def main():
    texts = sorted(collect_pt_fallbacks())
    print(f"Found {len(texts)} unique pt fallback strings")

    translator = GoogleTranslator(source="en", target="pt")
    tmap = {}
    ok = 0
    fail = 0

    for i, t in enumerate(texts):
        try:
            result = translator.translate(t)
            if result and result != t:
                tmap[t] = result
                ok += 1
            else:
                fail += 1
        except Exception:
            fail += 1

        if (i + 1) % 20 == 0:
            print(f"  pt: {i+1}/{len(texts)} | ok={ok} fail={fail}")

        # Rate limiting: 0.6s base + extra pause every 10 calls
        time.sleep(0.6)
        if (i + 1) % 10 == 0:
            time.sleep(1.5)

    print(f"\n  Result: {ok} translated, {fail} failed ({ok/len(texts)*100:.1f}%)")
    print(f"  Applying {len(tmap)} fixes...")
    apply_translations(tmap)
    print("Done")


if __name__ == "__main__":
    main()
