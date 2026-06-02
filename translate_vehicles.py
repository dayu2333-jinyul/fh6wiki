#!/usr/bin/env python3
"""Translate all vehicle JSON content from en → zh, batch per vehicle. Other langs copy en as placeholder."""
import json
import time
from pathlib import Path

from deep_translator import GoogleTranslator

DATA_DIR = Path(__file__).parent / "data"
LANGS = ["zh", "ja", "ko", "de", "es", "fr", "pt"]
DELIM = " ||| "


def collect_translatable(obj, path=""):
    """Recursively collect all {"en": "text"} dicts that need zh added."""
    items = []

    if isinstance(obj, dict):
        if "en" in obj and len(obj) == 1:
            items.append((path, obj))
        else:
            for key, val in obj.items():
                items.extend(collect_translatable(val, f"{path}.{key}" if path else key))
    elif isinstance(obj, list):
        for i, val in enumerate(obj):
            items.extend(collect_translatable(val, f"{path}[{i}]"))

    return items


def translate_vehicle(json_path: Path, translator: GoogleTranslator):
    """Translate one vehicle's content to zh, add other lang placeholders."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    items = collect_translatable(data)
    texts = [item[1]["en"] for item in items]

    # Batch translate to zh by joining with delimiter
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
    for batch in batches:
        combined = DELIM.join(batch)
        try:
            result = translator.translate(combined)
            translated.extend(result.split(DELIM))
        except Exception as e:
            print(f"    Translate chunk error: {e}, using English fallback")
            translated.extend(batch)
        time.sleep(0.5)

    if len(translated) == len(texts):
        for (path, obj), zh_text in zip(items, translated):
            obj["zh"] = zh_text.strip()
    else:
        print(f"    Warning: count mismatch ({len(translated)} vs {len(texts)}), per-item fallback")
        for (path, obj), t_text in zip(items, texts):
            try:
                time.sleep(0.3)
                obj["zh"] = translator.translate(t_text)
            except Exception:
                obj["zh"] = t_text

    # Copy en → other languages as placeholder
    for lang in LANGS[1:]:
        for path, obj in items:
            if lang not in obj:
                obj[lang] = obj["en"]

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return len(texts)


def main():
    translator = GoogleTranslator(source="en", target="zh-CN")
    files = sorted(DATA_DIR.glob("*.json"))
    total = 0

    for f in files:
        try:
            n = translate_vehicle(f, translator)
            total += n
            print(f"  OK: {f.name} ({n} strings)")
        except Exception as e:
            print(f"  FAIL: {f.name} — {e}")
            import traceback
            traceback.print_exc()

    print(f"\nDone: {len(files)} vehicles, {total} strings translated")


if __name__ == "__main__":
    main()
