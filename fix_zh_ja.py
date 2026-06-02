#!/usr/bin/env python3
"""Fix zh and ja translations — translate each string individually (delimiter method didn't work for CJK)."""
import json
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"


def collect_unique_en():
    files = sorted(DATA_DIR.glob("*.json"))
    all_texts = set()
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _collect(data, all_texts)
    return list(all_texts)


def _collect(obj, bag):
    if isinstance(obj, dict):
        if "en" in obj:
            bag.add(obj["en"])
        for v in obj.values():
            _collect(v, bag)
    elif isinstance(obj, list):
        for item in obj:
            _collect(item, bag)


def translate_one_by_one(texts, lang_code, label):
    translator = GoogleTranslator(source="en", target=lang_code)
    tmap = {}
    total = len(texts)
    for i, t in enumerate(texts):
        try:
            tmap[t] = translator.translate(t)
        except Exception:
            tmap[t] = t
        if i % 100 == 0 and i > 0:
            print(f"    [{label}] {i}/{total}")
    return tmap


def apply_one_lang(lang, tmap):
    files = sorted(DATA_DIR.glob("*.json"))
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _patch(data, lang, tmap)
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  Applied {lang} to {len(files)} files")


def _patch(obj, lang, tmap):
    if isinstance(obj, dict):
        if "en" in obj and obj["en"] in tmap:
            obj[lang] = tmap[obj["en"]]
        for v in obj.values():
            _patch(v, lang, tmap)
    elif isinstance(obj, list):
        for item in obj:
            _patch(item, lang, tmap)


def main():
    texts = collect_unique_en()
    print(f"{len(texts)} unique strings")

    for lang, code in [("zh", "zh-CN"), ("ja", "ja")]:
        print(f"\nTranslating {lang} ({code}) one-by-one...")
        tmap = translate_one_by_one(texts, code, lang)
        fallbacks = sum(1 for t in texts if tmap.get(t) == t)
        print(f"  {lang}: {len(tmap)} translations, {fallbacks} fallbacks")
        apply_one_lang(lang, tmap)

    print("\nDone")


if __name__ == "__main__":
    main()
