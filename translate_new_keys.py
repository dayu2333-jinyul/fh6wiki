#!/usr/bin/env python3
"""
Translate new i18n keys to 7 languages via Google Translate API.
Uses HTTP proxy at 127.0.0.1:7897
"""

import json
import urllib.request
import urllib.parse
import time
import sys
import os

BASE = '/Users/jin/Desktop/fh6wiki'
PROXY = 'http://127.0.0.1:7897'
API = 'https://translate.googleapis.com/translate_a/single'

# Language codes for Google Translate
LANG_MAP = {
    'zh': 'zh-CN',
    'ja': 'ja',
    'ko': 'ko',
    'de': 'de',
    'es': 'es',
    'fr': 'fr',
    'pt': 'pt',
}

# Gaming terminology corrections for each language
# Key: (lang, wrong_text_fragment) -> correct_text_fragment
CORRECTIONS = {
    'zh': {
        # "Handling" → 操控 (not 处理)
        '处理': '操控',
        # "Tune" → 调校 (not 曲调/调整)
        '调音': '调校',
        # "Launch" → 起步 (not 启动/发射)
        # Context-specific, fix later
    },
    'ja': {},
    'ko': {},
    'de': {},
    'es': {},
    'fr': {},
    'pt': {},
}

# Proxy setup
proxy_handler = urllib.request.ProxyHandler({
    'http': PROXY,
    'https': PROXY,
})
opener = urllib.request.build_opener(proxy_handler)

def translate_text(text, target_lang):
    """Translate text via Google Translate API through proxy"""
    params = urllib.parse.urlencode({
        'client': 'gtx',
        'sl': 'en',
        'tl': LANG_MAP[target_lang],
        'dt': 't',
        'q': text,
    })
    url = f"{API}?{params}"

    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        with opener.open(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data and data[0]:
                result = ''.join([item[0] for item in data[0] if item[0] is not None])
                return result
            return None
    except Exception as e:
        print(f"\n  Error translating '{text[:60]}': {e}")
        return None

def apply_corrections(text, lang):
    """Apply gaming terminology corrections"""
    if lang in CORRECTIONS:
        for wrong, correct in CORRECTIONS[lang].items():
            if wrong in text:
                text = text.replace(wrong, correct)
    return text

def translate_batch(texts, target_lang, batch_size=3, delay=0.15):
    """Translate a list of texts in batches"""
    results = {}
    total = len(texts)
    for i in range(0, total, batch_size):
        batch = texts[i:i+batch_size]
        for text in batch:
            translated = translate_text(text, target_lang)
            if translated:
                translated = apply_corrections(translated, target_lang)
                results[text] = translated
                sys.stdout.write('.')
            else:
                sys.stdout.write('X')
            sys.stdout.flush()
            time.sleep(delay)
        # Progress indicator
        done = min(i + batch_size, total)
        if done % 20 == 0 or done == total:
            sys.stdout.write(f' {done}/{total}')
            sys.stdout.flush()
    print()
    return results

def main():
    # Load new keys
    with open('/tmp/new_keys.json', 'r', encoding='utf-8') as f:
        new_keys = json.load(f)

    # Extract unique texts (values)
    texts = list(set(new_keys.values()))
    print(f"Translating {len(texts)} unique texts to {len(LANG_MAP)} languages\n")

    for lang_code, google_code in LANG_MAP.items():
        lang_file = f'{BASE}/lang/{lang_code}.json'

        # Load existing translations
        with open(lang_file, 'r', encoding='utf-8') as f:
            existing = json.load(f)

        # Find keys that need translation: either missing or still have English value
        keys_to_translate = {}
        for key, en_value in new_keys.items():
            current_val = existing.get(key, '')
            # Translate if missing or if value equals English (untranslated placeholder)
            if key not in existing or current_val == en_value:
                keys_to_translate[key] = en_value

        if not keys_to_translate:
            print(f"  {lang_code}: all keys already exist, skipping")
            continue

        unique_texts = list(set(keys_to_translate.values()))

        print(f"  {lang_code} ({google_code}): {len(keys_to_translate)} keys, {len(unique_texts)} unique texts ", end='')

        translations = translate_batch(unique_texts, lang_code)

        # Apply to keys
        missing = 0
        for key, en_value in keys_to_translate.items():
            if en_value in translations:
                existing[key] = translations[en_value]
            else:
                existing[key] = en_value
                missing += 1

        if missing:
            print(f"    ⚠️ {missing} translations missing, using English fallback")

        # Sort keys alphabetically
        sorted_keys = sorted(existing.keys())
        sorted_data = {k: existing[k] for k in sorted_keys}

        # Write
        with open(lang_file, 'w', encoding='utf-8') as f:
            json.dump(sorted_data, f, ensure_ascii=False, indent=2)
            f.write('\n')

        print(f"    Saved {len(existing)} total keys ✓")

    print("\nAll translations done!")

if __name__ == '__main__':
    main()
