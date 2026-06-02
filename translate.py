#!/usr/bin/env python3
"""Translate en.json to 7 other languages using googletrans."""
import json, time, sys, os

os.environ['http_proxy'] = 'http://127.0.0.1:7897'
os.environ['https_proxy'] = 'http://127.0.0.1:7897'

from googletrans import Translator

LANG_MAP = {
    'zh': 'zh-CN',
    'ja': 'ja',
    'ko': 'ko',
    'de': 'de',
    'es': 'es',
    'fr': 'fr',
    'pt': 'pt',
}

# Keys whose values should NOT be translated (code-like, proper nouns, etc.)
SKIP_KEYS = {
    'lang_zh', 'lang_ja', 'lang_ko', 'lang_de', 'lang_es', 'lang_fr', 'lang_pt',
}

def translate_text(translator, text, dest, retries=3):
    for attempt in range(retries):
        try:
            result = translator.translate(text, dest=dest, src='en')
            return result.text
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1.0 * (attempt + 1))
            else:
                print(f"  FAIL [{dest}]: {text[:50]}... → {e}", flush=True)
                return None

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    with open('lang/en.json', 'r', encoding='utf-8') as f:
        en = json.load(f)

    keys = list(en.keys())
    print(f"Total keys: {len(keys)}", flush=True)

    translator = Translator()

    for lang_code, tl_code in LANG_MAP.items():
        out_path = f'lang/{lang_code}.json'
        if os.path.exists(out_path):
            print(f"  {lang_code}: already exists, skip", flush=True)
            continue

        print(f"[{lang_code}] Translating...", flush=True)
        result = {}
        failed = 0

        for i, key in enumerate(keys):
            text = en[key]
            # Skip language-native labels, very short values, and key suffixes
            if key in SKIP_KEYS or key.endswith('_val') or len(text) < 2:
                result[key] = text
            else:
                translated = translate_text(translator, text, tl_code)
                if translated:
                    result[key] = translated
                else:
                    result[key] = text
                    failed += 1

            if (i + 1) % 50 == 0:
                print(f"  [{lang_code}] {i+1}/{len(keys)}", flush=True)
            time.sleep(0.12)

        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"  [{lang_code}] DONE: {len(keys)} keys, {failed} failed", flush=True)

    print("All translations complete!", flush=True)

if __name__ == '__main__':
    main()
