#!/usr/bin/env python3
"""Extract all new i18n keys from HTML files and add them to lang packs with translations."""
import json, re
from pathlib import Path
from deep_translator import GoogleTranslator

ROOT = Path(__file__).parent
LANG_DIR = ROOT / "lang"
LANGS = {"zh": "zh-CN", "ja": "ja", "ko": "ko", "de": "de", "es": "es", "fr": "fr", "pt": "pt"}

# Load existing lang packs
lang_packs = {}
for lang in ["en"] + list(LANGS.keys()):
    with open(LANG_DIR / f"{lang}.json", "r", encoding="utf-8") as f:
        lang_packs[lang] = json.load(f)

existing_keys = set(lang_packs["en"].keys())

# Extract all i18n keys from HTML files
HTML_FILES = sorted(ROOT.glob("*.html")) + sorted((ROOT / "vehicles").glob("*.html"))
new_keys = set()
for fp in HTML_FILES:
    with open(fp, "r", encoding="utf-8") as f:
        html = f.read()
    for attr in ["data-i18n", "data-i18n-html", "data-i18n-placeholder", "data-i18n-title", "data-i18n-aria"]:
        for m in re.finditer(rf'{attr}="([^"]+)"', html):
            key = m.group(1)
            if key not in existing_keys:
                new_keys.add(key)

if not new_keys:
    print("No new keys found!")
    exit()

print(f"Found {len(new_keys)} new i18n keys")

# Get English text from HTML for each new key
key_to_en = {}
for fp in HTML_FILES:
    with open(fp, "r", encoding="utf-8") as f:
        html = f.read()

    # data-i18n: simple text content
    pattern1 = r'data-i18n="([^"]+)"[^>]*>([^<]+)</'
    for m in re.finditer(pattern1, html):
        key = m.group(1)
        text = m.group(2).strip()
        if key in new_keys and key not in key_to_en and text:
            key_to_en[key] = text

    # data-i18n-html: inner HTML content
    for m in re.finditer(r'data-i18n-html="([^"]+)"', html):
        key = m.group(1)
        if key in new_keys and key not in key_to_en:
            pos = m.end()
            tag_start = html.rfind("<", 0, m.start())
            if tag_start < 0:
                continue
            tag_match = re.match(r'<(\w+)', html[tag_start:])
            if not tag_match:
                continue
            tag = tag_match.group(1)
            depth = 1
            i = tag_start + len(tag) + 1
            while i < len(html) and depth > 0:
                next_open = html.find(f"<{tag}", i)
                next_close = html.find(f"</{tag}>", i)
                if next_close < 0:
                    break
                if 0 <= next_open < next_close:
                    depth += 1
                    i = next_open + len(tag) + 1
                else:
                    depth -= 1
                    if depth == 0:
                        inner_html = html[pos + 1:next_close]
                        key_to_en[key] = inner_html.strip()
                        break
                    i = next_close + len(tag) + 3

for key in new_keys:
    if key not in key_to_en:
        key_to_en[key] = key
        print(f"  ⚠ no text: {key}")

print(f"\nTranslating {len(key_to_en)} keys to {len(LANGS)} languages...")

# Add to en pack first
for key, en_text in key_to_en.items():
    lang_packs["en"][key] = en_text

# Save en pack
with open(LANG_DIR / "en.json", "w", encoding="utf-8") as f:
    json.dump(lang_packs["en"], f, ensure_ascii=False, indent=2)
print(f"Saved en.json ({len(lang_packs['en'])} keys)")

# Translate each non-English language
for lang_key, lang_code in LANGS.items():
    translator = GoogleTranslator(source="en", target=lang_code)
    new_count = 0
    fallback_count = 0
    for key, en_text in key_to_en.items():
        try:
            lang_packs[lang_key][key] = translator.translate(en_text)
            new_count += 1
        except Exception:
            lang_packs[lang_key][key] = en_text
            fallback_count += 1
        if new_count % 20 == 0 and new_count > 0:
            print(f"  [{lang_key}] {new_count}/{len(key_to_en)}")

    with open(LANG_DIR / f"{lang_key}.json", "w", encoding="utf-8") as f:
        json.dump(lang_packs[lang_key], f, ensure_ascii=False, indent=2)
    print(f"  Saved {lang_key}.json: {new_count} translated, {fallback_count} fallbacks")

print("\nDone!")
