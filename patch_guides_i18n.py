#!/usr/bin/env python3
"""Targeted fix: guides.html and beginner-guide.html missing i18n attributes."""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent

with open(ROOT / "lang" / "en.json", "r", encoding="utf-8") as f:
    EN_PACK = json.load(f)


def patch_guides(html):
    """Fix guides.html: add missing data-i18n attributes."""
    fixes = 0

    # 1. Card heads with SVGs — wrap text in span with data-i18n (SVG stays intact)
    card_head_map = {
        "Auction House — The Fastest Path to Wealth": "guides_auction_title",
        "Credits Boosters": "guides_boosters_title",
        "Passive Income Sources": "guides_passive_title",
        "Best Races for Raw Credits": "guides_best_races_title",
        "Skill Chain Farming — The XP Engine": "guides_skill_chain_title",
        "Top XP Events": "guides_top_xp_title",
    }
    for en_text, key in card_head_map.items():
        if key not in EN_PACK:
            continue
        pattern = rf'(<div class="info-card-head">)(<svg.+?</svg>)\s*{re.escape(en_text)}\s*(</div>)'
        if re.search(pattern, html, re.DOTALL):
            repl = rf'\1\2 <span data-i18n="{key}">{en_text}</span>\3'
            html = re.sub(pattern, repl, html, flags=re.DOTALL)
            fixes += 1
            print(f"  ✓ card head: {key}")

    # 2. Race types <p> descriptions — add data-i18n
    race_desc_map = {
        "Closed tarmac circuits — high speed, sweeping corners. Tune for grip and speed.": "guides_racetype_road_desc",
        "Loose surface rally — gravel, mud, dirt. AWD and rally tires are essential.": "guides_racetype_dirt_desc",
        "Rough terrain with jumps and water crossings. High suspension, off-road tires.": "guides_racetype_cross_desc",
        "Night racing with traffic. No barriers — civilian cars are obstacles. Grip over speed.": "guides_racetype_street_desc",
        "Pure straight-line acceleration. Launch, gearing, tire compound — milliseconds count.": "guides_racetype_drag_desc",
        "Scored by angle, speed, duration. Drift suspension + tires, RWD. Finesse over power.": "guides_racetype_drift_desc",
    }
    for en_text, key in race_desc_map.items():
        if key not in EN_PACK:
            continue
        pattern = f"<p>{re.escape(en_text)}</p>"
        if pattern in html:
            html = html.replace(pattern, f'<p data-i18n="{key}">{en_text}</p>')
            fixes += 1
            print(f"  ✓ race desc: {key}")

    # 3. Beginner tips — add data-i18n-html
    tip_pattern = r'(<a class="tip-card">)(<span class="tip-num">\d+</span><span class="tip-text">(.+?)</span></a>)'
    tip_matches = list(re.finditer(tip_pattern, html, re.DOTALL))
    for idx, m in enumerate(tip_matches):
        full = m.group(0)
        if "data-i18n" in full:
            continue
        key = f"guides_beginner_tip{idx + 1}"
        new_full = (
            f'<a class="tip-card" data-i18n-html="{key}">'
            + m.group(2)
        )
        html = html.replace(full, new_full)
        fixes += 1
        print(f"  ✓ beginner tip: {key}")

    # 4. Missing <small> in guide nav cards
    nav_sub_map = {
        "Advanced editor techniques & vinyl group tips": "guides_nav_livery_sub",
        "Optimal car picks for road, dirt, drag, drift & more": "guides_nav_best_race_type_sub",
        "Max FP per week, Arcade rewards & shop priorities": "guides_nav_forzathon_sub",
        "Best cars, tunes & drift zone scoring guide": "guides_nav_drifting_sub",
        "Advanced camera settings & composition guide": "guides_nav_photo_sub",
        "Top picks for every class & budget": "guides_nav_starter_sub",
        "Every secret unlock & barn find vehicle": "guides_nav_hidden_sub",
        "All boards, houses & free fast travel unlock": "guides_nav_fast_travel_sub",
        "How seasons affect gameplay & car choice": "guides_nav_seasons_sub",
        "Ranked, Horizon Open & convoy basics": "guides_nav_online_sub",
        "All achievements & fastest completion routes": "guides_nav_achievement_sub",
    }
    for en_text, key in nav_sub_map.items():
        if key not in EN_PACK:
            continue
        pattern = f"<small>{re.escape(en_text)}</small>"
        if pattern in html and f'data-i18n="{key}"' not in html[html.find(pattern) - 200:html.find(pattern) + 200]:
            html = html.replace(pattern, f'<small data-i18n="{key}">{en_text}</small>')
            fixes += 1
            print(f"  ✓ nav sub: {key}")

    # 5. Tuning Basics — add data-i18n-html to kv-row divs
    # Collect all kv-rows that don't have i18n
    kv_no_i18n_pattern = r'<div class="kv-row(?: tip)?"(?![^>]*data-i18n)([^>]*)>(.+?)</div>'
    kv_matches = list(re.finditer(kv_no_i18n_pattern, html, re.DOTALL))

    # Only process kv-rows inside tuning-grid (after "Tuning Basics" heading)
    tuning_start = html.find('id="tuning"')
    if tuning_start < 0:
        tuning_start = html.find("Tuning Basics")

    for m in kv_matches:
        full = m.group(0)
        pos = html.find(full)
        if pos < tuning_start:
            continue

        # Find which section we're in by looking back for h3
        before = html[:pos]
        h3s = list(re.finditer(r'data-i18n(?:-html)?="guides_tuning_(\w+)"', before))
        if not h3s:
            continue
        section = h3s[-1].group(1)

        # Extract label and text from the kv-row
        inner = m.group(2).strip()
        span_match = re.match(r'(<span>[^<]*</span>)\s*(.*)', inner, re.DOTALL)
        if not span_match:
            continue
        span_html = span_match.group(1)
        text = span_match.group(2).strip()
        if not text:
            continue

        label_slug = re.sub(r'<[^>]+>', '', span_html).strip().lower()[:20]
        label_slug = re.sub(r'[^a-z0-9]', '_', label_slug).strip('_')
        text_slug = re.sub(r'[^a-z0-9]', '_', text.lower()[:30]).strip('_')
        key = f"guides_tuning_{section}_{label_slug}"[:55]
        if len(text_slug) > 5:
            key = f"guides_tuning_{section}_{label_slug}_{text_slug}"[:65]

        new_div = (
            f'<div class="kv-row" data-i18n-html="{key}"{m.group(1) or ""}>'
            + inner
            + "</div>"
        )
        html = html.replace(full, new_div, 1)
        fixes += 1
        print(f"  ✓ tuning kv: {key}")

    print(f"\n  Total fixes applied: {fixes}")
    return html


def main():
    # Patch guides.html
    fp = ROOT / "guides.html"
    with open(fp, "r", encoding="utf-8") as f:
        html = f.read()

    print("=== Patching guides.html ===")
    html = patch_guides(html)

    with open(fp, "w", encoding="utf-8") as f:
        f.write(html)
    print("  → written\n")


if __name__ == "__main__":
    main()
