#!/usr/bin/env python3
"""Fix remaining untagged cells in guides.html + add missing keys to en.json"""

import json

BASE = '/Users/jin/Desktop/fh6wiki'

# New keys for remaining untagged texts
NEW_KEYS = {
    "guides_desc_s2_balanced_mixed": "Balanced for mixed circuits",
    "guides_desc_s2_awd_beginner": "AWD stability, beginner friendly",
    "guides_desc_b_rally_pedigree": "Rally pedigree, dirt grip",
    "guides_tune_stiff_minus20": "Stiff −20%",
    "guides_tune_soft_plus10": "Soft +10%",
    "guides_tune_soft_plus20": "Soft +20%",
    "guides_tune_lowest": "Lowest",
    "guides_tune_plus2_clicks": "+2 clicks",
    "guides_tune_plus4_clicks": "+4 clicks",
    "guides_tune_52pct_front": "52% Front",
    "guides_tune_55pct_front": "55% Front",
    "guides_tune_58pct_front": "58% Front",
}

# Add to en.json
with open(f'{BASE}/lang/en.json', 'r') as f:
    en = json.load(f)

added = 0
for k, v in NEW_KEYS.items():
    if k not in en:
        en[k] = v
        added += 1

# Sort
sorted_keys = sorted(en.keys())
en = {k: en[k] for k in sorted_keys}

with open(f'{BASE}/lang/en.json', 'w') as f:
    json.dump(en, f, ensure_ascii=False, indent=2)
    f.write('\n')

print(f"Added {added} new keys to en.json (total: {len(en)})")

# Save for translation
with open('/tmp/remaining_keys.json', 'w') as f:
    json.dump(NEW_KEYS, f, ensure_ascii=False, indent=2)

print("Keys saved to /tmp/remaining_keys.json")
