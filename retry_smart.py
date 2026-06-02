#!/usr/bin/env python3
"""Smart retry: filter proper nouns, then translate remaining fallbacks for de/fr/ja."""
import json, time, re
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"
LANGS = {"de": "de", "fr": "fr", "ja": "ja"}

# Known proper nouns that should NOT be translated
CAR_BRANDS = {
    "Acura", "Aston Martin", "Audi", "BMW", "Bugatti", "Chevrolet", "Dodge",
    "Ferrari", "Ford", "Hennessey", "Honda", "Jaguar", "Koenigsegg",
    "Lamborghini", "Lotus", "Mazda", "McLaren", "Mercedes", "Mercedes-AMG",
    "Mercedes-Benz", "Mitsubishi", "Nissan", "Pagani", "Porsche", "Rimac",
    "Subaru", "Toyota", "Volkswagen",
}


def is_proper_noun(text):
    """Check if text is a proper noun that shouldn't be translated."""
    t = text.strip()

    # Short strings that are acronyms, model codes, or single terms
    if len(t) <= 5:
        return True

    # Car brand name + model (e.g. "Acura NSX", "BMW M3 GTR")
    for brand in CAR_BRANDS:
        if t.startswith(brand) and len(t.split()) <= 4:
            return True

    # Contains emoji + short text (e.g. "🌵 Cross Country")
    if any(ord(c) > 127 for c in t[:2]) and len(t) < 30:
        return True

    # Looks like a standalone model name: starts with uppercase letter+number pattern
    # e.g. "Audi R8 V10 Plus" without brand prefix
    words = t.split()
    has_alphanum = any(bool(re.search(r'\d', w)) for w in words)
    if has_alphanum and len(words) <= 4 and words[0][0].isupper():
        uppercase_words = sum(1 for w in words if w and w[0].isupper() if len(w) > 2)
        if uppercase_words >= 2:
            return True

    return False


def collect_fallbacks(lang):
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
        all_texts = sorted(collect_fallbacks(lang_code))
        proper = [t for t in all_texts if is_proper_noun(t)]
        to_translate = [t for t in all_texts if not is_proper_noun(t)]

        print(f"\n[{lang_code}] {len(all_texts)} total fallbacks")
        print(f"  Proper nouns (skip): {len(proper)}")
        print(f"  To translate: {len(to_translate)}")

        if not to_translate:
            print(f"  Nothing to translate, skipping")
            continue

        translator = GoogleTranslator(source="en", target=lang_code)
        tmap = {}
        ok = 0
        fail = 0

        for i, t in enumerate(to_translate):
            try:
                result = translator.translate(t)
                if result and result != t:
                    tmap[t] = result
                    ok += 1
                else:
                    fail += 1
            except Exception:
                fail += 1

            if (i + 1) % 10 == 0:
                print(f"  [{lang_code}] {i+1}/{len(to_translate)} | ok={ok} fail={fail}")

            time.sleep(0.8)

        print(f"  [{lang_code}] Result: {ok} translated, {fail} failed")
        proper_kept = len(proper)
        print(f"  [{lang_code}] Proper nouns kept as-is: {proper_kept}")
        if tmap:
            apply_translations(tmap, lang_code)

    print("\nDone!")


if __name__ == "__main__":
    main()
