#!/usr/bin/env python3
"""Batch-translate en.json using googletrans with string batching."""
import json, time, sys, os

os.environ['http_proxy'] = 'http://127.0.0.1:7897'
os.environ['https_proxy'] = 'http://127.0.0.1:7897'

from googletrans import Translator

SEP = ' [SEP] '
SEP_SPLIT = 'SEP'
BATCH_SIZE = 40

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

def batch_translate(translator, texts, dest, retries=3):
    """Translate a batch of texts joined by separator."""
    combined = SEP.join(texts)
    for attempt in range(retries):
        try:
            result = translator.translate(combined, dest=dest, src='en')
            translated_text = result.text
            # Split by SEP or variations (Google might strip spaces)
            translated_parts = [p.strip() for p in translated_text.split(SEP_SPLIT)]
            # Also try original SEP if that didn't work
            if len(translated_parts) != len(texts):
                translated_parts = [p.strip() for p in translated_text.split(SEP)]
            if len(translated_parts) == len(texts):
                return translated_parts
            else:
                print(f"  Batch split mismatch: {len(translated_parts)} vs {len(texts)}, retrying...", flush=True)
                time.sleep(1)
        except Exception as e:
            print(f"  Batch error (attempt {attempt+1}): {e}", flush=True)
            if attempt < retries - 1:
                time.sleep(2.0 * (attempt + 1))
    return None

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    with open('lang/en.json', 'r', encoding='utf-8') as f:
        en = json.load(f)

    keys = list(en.keys())
    print(f"Total keys: {len(keys)}", flush=True)

    # Filter translatable keys
    translatable = [(k, en[k]) for k in keys if k not in SKIP_KEYS and not k.endswith('_val') and len(en[k]) >= 2]
    non_translatable = [(k, en[k]) for k in keys if k in SKIP_KEYS or k.endswith('_val') or len(en[k]) < 2]

    print(f"Translatable: {len(translatable)}, Skip: {len(non_translatable)}", flush=True)

    translator = Translator()

    for lang_code, tl_code in LANG_MAP.items():
        out_path = f'lang/{lang_code}.json'
        if os.path.exists(out_path):
            print(f"  [{lang_code}] already exists, skip", flush=True)
            continue

        print(f"[{lang_code}] Starting batch translation...", flush=True)
        result = {}
        failed_count = 0

        # Add non-translatable keys directly
        for k, v in non_translatable:
            result[k] = v

        # Batch translate
        batches = [translatable[i:i+BATCH_SIZE] for i in range(0, len(translatable), BATCH_SIZE)]
        total_batches = len(batches)

        for bi, batch in enumerate(batches):
            texts = [v for _, v in batch]
            batch_keys = [k for k, _ in batch]

            translated = batch_translate(translator, texts, tl_code)
            if translated:
                for k, v in zip(batch_keys, translated):
                    result[k] = v.strip()
            else:
                # Fall back to individual translation for this batch
                print(f"  Batch {bi+1} failed, falling back to individual...", flush=True)
                for k, text in batch:
                    try:
                        r = translator.translate(text, dest=tl_code, src='en')
                        result[k] = r.text
                        time.sleep(0.08)
                    except Exception as e:
                        result[k] = text
                        failed_count += 1
                        time.sleep(0.5)

            print(f"  [{lang_code}] batch {bi+1}/{total_batches} done", flush=True)
            time.sleep(0.3)

        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"  [{lang_code}] SAVED: {len(result)} keys, {failed_count} failed", flush=True)

    print("All done!", flush=True)

if __name__ == '__main__':
    main()
