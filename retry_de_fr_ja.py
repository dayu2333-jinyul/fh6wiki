#!/usr/bin/env python3
"""Re-translate de/fr/ja fallback strings in data/*.json with rate-limit-friendly delays."""
import json, time
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"
LANGS = {"de": "de", "fr": "fr", "ja": "ja"}


def collect_fallbacks(lang):
    """Collect all unique en strings where target_lang == en across all data files."""
    unique_en = set()
    for fp in sorted(DATA_DIR.glob("*.json")):
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _find_fb(data, unique_en, lang)
    return unique_en


def _find_fb(obj, bag, lang):
    if isinstance(obj, dict):
        if "en" in obj and lang in obj and obj[lang] == obj["en"]:
            bag.add(obj["en"])
        for v in obj.values():
            _find_fb(v, bag, lang)
    elif isinstance(obj, list):
        for item in obj:
            _find_fb(item, bag, lang)


def apply_translations(tmap, lang):
    """Apply translations to all data files."""
    files = sorted(DATA_DIR.glob("*.json"))
    applied = 0
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        count = _patch(data, tmap, lang)
        if count > 0:
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        applied += count
    print(f"    Applied {applied} translations across {len(files)} files")


def _patch(obj, tmap, lang):
    count = 0
    if isinstance(obj, dict):
        if "en" in obj and obj["en"] in tmap:
            obj[lang] = tmap[obj["en"]]
            count += 1
        for v in obj.values():
            count += _patch(v, tmap, lang)
    elif isinstance(obj, list):
        for item in obj:
            count += _patch(item, tmap, lang)
    return count


def main():
    for lang_code in ["de", "fr", "ja"]:
        texts = sorted(collect_fallbacks(lang_code))
        print(f"\n[{lang_code}] {len(texts)} unique fallback strings")

        if not texts:
            print(f"  No fallbacks, skipping")
            continue

        translator = GoogleTranslator(source="en", target=lang_code)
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
                print(f"  [{lang_code}] {i+1}/{len(texts)} | ok={ok} fail={fail}")

            time.sleep(0.5)
            if (i + 1) % 10 == 0:
                time.sleep(1.0)

        print(f"  [{lang_code}] Result: {ok} translated, {fail} failed ({ok/len(texts)*100:.1f}%)")
        if tmap:
            apply_translations(tmap, lang_code)

    print("\nDone!")


if __name__ == "__main__":
    main()
