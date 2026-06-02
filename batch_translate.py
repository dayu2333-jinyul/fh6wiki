#!/usr/bin/env python3
"""Batch translate all vehicle JSON strings to 7 languages via Google Translate.
Collect all unique strings first, de-duplicate, then translate with no artificial delays."""
import json
import time
from pathlib import Path
from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"
LANGS = {"zh": "zh-CN", "ja": "ja", "ko": "ko", "de": "de", "es": "es", "fr": "fr", "pt": "pt"}
DELIM = " ||| "


def collect_all_strings():
    files = sorted(DATA_DIR.glob("*.json"))
    all_texts = set()
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _collect_leaves(data, all_texts)
    return list(all_texts)


def _collect_leaves(obj, bag):
    if isinstance(obj, dict):
        if "en" in obj:
            bag.add(obj["en"])
        for v in obj.values():
            _collect_leaves(v, bag)
    elif isinstance(obj, list):
        for item in obj:
            _collect_leaves(item, bag)


def batch_translate(texts, target_lang_code, label):
    translator = GoogleTranslator(source="en", target=target_lang_code)
    results = {}

    chunk_size = 4000
    sep_len = len(DELIM)
    batches = []
    batch = []
    batch_len = 0

    for t in texts:
        if batch and batch_len + sep_len + len(t) > chunk_size:
            batches.append(batch)
            batch = []
            batch_len = 0
        batch.append(t)
        batch_len += len(t) + (sep_len if batch_len > 0 else 0)
    if batch:
        batches.append(batch)

    translated = []
    for i, batch in enumerate(batches):
        combined = DELIM.join(batch)
        try:
            result = translator.translate(combined)
            parts = result.split(DELIM)
            translated.extend(parts)
        except Exception as e:
            print(f"    [{label}] batch {i+1}/{len(batches)} error: {e}, fallback to EN")
            translated.extend(batch)

    if len(translated) == len(texts):
        for orig, tx in zip(texts, translated):
            results[orig] = tx.strip()
    else:
        print(f"    [{label}] count mismatch ({len(translated)} vs {len(texts)})")
        for orig, tx in zip(texts, translated):
            results[orig] = tx.strip()
        for t in texts:
            if t not in results:
                results[t] = t

    return results


def apply_translations(translation_maps):
    files = sorted(DATA_DIR.glob("*.json"))
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        _patch_leaves(data, translation_maps)
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  OK: {fp.name}")


def _patch_leaves(obj, tmaps):
    if isinstance(obj, dict):
        if "en" in obj:
            en = obj["en"]
            for lang in LANGS:
                if lang in tmaps and en in tmaps[lang]:
                    obj[lang] = tmaps[lang][en]
        for v in obj.values():
            _patch_leaves(v, tmaps)
    elif isinstance(obj, list):
        for item in obj:
            _patch_leaves(item, tmaps)


def main():
    print("Collecting unique strings from all vehicles...")
    texts = collect_all_strings()
    print(f"  {len(texts)} unique strings, {sum(len(t) for t in texts)} total chars")

    translation_maps = {}

    for lang_key, lang_code in LANGS.items():
        print(f"\nTranslating to {lang_key} ({lang_code})...")
        start = time.time()
        tmap = batch_translate(texts, lang_code, lang_key)
        translation_maps[lang_key] = tmap
        elapsed = time.time() - start
        untranslated = sum(1 for t in texts if tmap.get(t) == t)
        print(f"  {elapsed:.0f}s, {len(tmap)} entries, {untranslated} fallbacks")

    print("\nApplying translations to JSON files...")
    apply_translations(translation_maps)
    print(f"\nDone: {len(LANGS)} languages × {len(texts)} strings")


if __name__ == "__main__":
    main()
