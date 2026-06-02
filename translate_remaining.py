#!/usr/bin/env python3
"""Translate remaining 12 keys to 7 languages"""

import json
import urllib.request
import urllib.parse
import time
import sys

BASE = '/Users/jin/Desktop/fh6wiki'
PROXY = 'http://127.0.0.1:7897'
API = 'https://translate.googleapis.com/translate_a/single'

LANG_MAP = {
    'zh': 'zh-CN', 'ja': 'ja', 'ko': 'ko',
    'de': 'de', 'es': 'es', 'fr': 'fr', 'pt': 'pt',
}

proxy_handler = urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY})
opener = urllib.request.build_opener(proxy_handler)

def translate(text, tl):
    params = urllib.parse.urlencode({'client': 'gtx', 'sl': 'en', 'tl': LANG_MAP[tl], 'dt': 't', 'q': text})
    url = f"{API}?{params}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with opener.open(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data and data[0]:
                return ''.join([item[0] for item in data[0] if item[0] is not None])
    except Exception as e:
        print(f"  Error: {e}")
    return None

with open('/tmp/remaining_keys.json', 'r') as f:
    new_keys = json.load(f)

texts = list(new_keys.values())
print(f"Translating {len(texts)} texts to 7 languages\n")

for lang_code in LANG_MAP:
    lang_file = f'{BASE}/lang/{lang_code}.json'
    with open(lang_file, 'r') as f:
        existing = json.load(f)

    to_translate = {}
    for key, en_val in new_keys.items():
        if key not in existing or existing[key] == en_val:
            to_translate[key] = en_val

    if not to_translate:
        print(f"  {lang_code}: all keys exist, skipping")
        continue

    unique = list(set(to_translate.values()))
    translations = {}
    for text in unique:
        t = translate(text, lang_code)
        if t:
            translations[text] = t
            sys.stdout.write('.')
        else:
            sys.stdout.write('X')
        sys.stdout.flush()
        time.sleep(0.15)
    print()

    for key, en_val in to_translate.items():
        existing[key] = translations.get(en_val, en_val)

    sorted_keys = sorted(existing.keys())
    sorted_data = {k: existing[k] for k in sorted_keys}

    with open(lang_file, 'w') as f:
        json.dump(sorted_data, f, ensure_ascii=False, indent=2)
        f.write('\n')

    print(f"  {lang_code}: {len(existing)} keys saved ✓")

print("\nDone!")
