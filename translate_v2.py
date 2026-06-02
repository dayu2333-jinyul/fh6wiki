#!/usr/bin/env python3
"""Translate en.json using deep_translator with explicit proxy."""
import json, time, sys, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from deep_translator import GoogleTranslator

PROXY = {'https': 'http://127.0.0.1:7897', 'http': 'http://127.0.0.1:7897'}

LANG_MAP = {
    'zh': 'zh-CN',
    'ja': 'ja',
    'ko': 'ko',
    'de': 'de',
    'es': 'es',
    'fr': 'fr',
    'pt': 'pt',
}

SKIP_KEYS = {
    'lang_zh', 'lang_ja', 'lang_ko', 'lang_de', 'lang_es', 'lang_fr', 'lang_pt',
}

def main():
    with open('lang/en.json', 'r', encoding='utf-8') as f:
        en = json.load(f)

    keys = list(en.keys())
    translatable = [(k, en[k]) for k in keys
                    if k not in SKIP_KEYS
                    and not k.endswith('_val')
                    and len(en[k]) >= 2]
    skip = [(k, en[k]) for k in keys
            if k in SKIP_KEYS or k.endswith('_val') or len(en[k]) < 2]

    print(f"Keys: {len(keys)} total, {len(translatable)} translatable, {len(skip)} skip", flush=True)

    for lang_code, tl_code in LANG_MAP.items():
        out_path = f'lang/{lang_code}.json'
        if os.path.exists(out_path):
            print(f"  [{lang_code}] exists, skip", flush=True)
            continue

        print(f"[{lang_code}] translating {len(translatable)} strings...", flush=True)
        result = {}
        failed = 0

        # Add skip keys
        for k, v in skip:
            result[k] = v

        # Translate in batches of 40 for speed, but individual API calls
        total = len(translatable)
        for i, (key, text) in enumerate(translatable):
            try:
                gt = GoogleTranslator(source='en', target=tl_code, proxies=PROXY)
                translated = gt.translate(text)
                result[key] = translated
            except Exception as e:
                result[key] = text
                failed += 1
                if failed <= 3:
                    print(f"  [{lang_code}] err: {str(e)[:80]}", flush=True)

            if (i + 1) % 50 == 0:
                pct = (i+1) * 100 // total
                print(f"  [{lang_code}] {i+1}/{total} ({pct}%) failed={failed}", flush=True)
            time.sleep(0.08)

        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"  [{lang_code}] DONE: {len(result)} keys, {failed} failed", flush=True)

    print("All translations complete!", flush=True)

if __name__ == '__main__':
    main()
