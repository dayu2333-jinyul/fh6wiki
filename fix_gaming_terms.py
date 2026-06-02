#!/usr/bin/env python3
"""Fix gaming terminology errors in machine translations"""

import json

BASE = '/Users/jin/Desktop/fh6wiki'

# Corrections for each language: {key: correct_text}
FIXES = {
    'zh': {
        # Dungeon Signs
        'compare_stunts_danger_signs': '危险标志',
        'compare_stunts_danger_hardest': '火山发射台 — 500米',
        # Speed Traps
        'cars_type_hypercars_best': 'S2 公路赛、测速区间',
        'cars_type_supercars_best': 'S1 公路赛、测速区间',
        'cars_type_rally_best': '泥地赛、拓荒者之门',
        'cars_type_offroad_best': '越野赛、危险标志',
        'cars_type_muscle_best': 'A级街头赛、直线加速',
        'cars_type_electric_best': '直线加速、起步发射',
        # Wheelspin
        'bg_credits_wheelspin': '轮转抽奖',
        # Tuning
        'guides_tune_stiff_minus20': '偏硬 -20%',
        # Handling → 操控 fix (many keys may have this)
    },
    'ja': {
        'compare_stunts_danger_signs': 'デンジャーサイン',
        'compare_stunts_danger_hardest': '火山ジャンプ — 500m',
        'bg_credits_wheelspin': 'ホイールスピン',
        'guides_tune_stiff_minus20': '固め -20%',
    },
}

for lang, fixes in FIXES.items():
    filepath = f'{BASE}/lang/{lang}.json'
    with open(filepath, 'r') as f:
        data = json.load(f)

    fixed = 0
    for key, correct in fixes.items():
        if key in data and data[key] != correct:
            print(f"  {lang}: {key}")
            print(f"    was: {data[key][:60]}")
            print(f"    now: {correct[:60]}")
            data[key] = correct
            fixed += 1

    if fixed:
        with open(filepath, 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print(f"  {lang}: {fixed} fixes applied\n")

print("Done!")
