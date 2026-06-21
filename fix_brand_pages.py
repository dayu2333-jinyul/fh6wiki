#!/usr/bin/env python3
"""补全品牌页漏车 — 根据 ENTITIES.json 往 brands/*.html 插入缺失车辆卡片"""
import json, re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
ENTITIES = json.loads((ROOT / ".site-facts" / "ENTITIES.json").read_text())

# 品牌 → 车辆列表
brand_vehicles = defaultdict(list)
for v in ENTITIES["vehicles"]:
    brand_vehicles[v["brand"]].append(v)

fixed = 0
for bf in sorted((ROOT / "brands").glob("*.html")):
    html = bf.read_text()
    brand_name = bf.stem.replace("-", " ")

    # 匹配品牌名
    vehicles = [v for v in ENTITIES["vehicles"] if v["brand"].lower() == brand_name.lower()]
    if not vehicles:
        continue

    # 检查哪些车辆已在页面中
    missing = []
    for v in vehicles:
        slug_in_html = v["slug"] in html.lower()
        name_in_html = v["name"].lower() in html.lower()
        if not slug_in_html and not name_in_html:
            missing.append(v)

    if not missing:
        continue

    # 生成新卡片 HTML
    new_cards = ""
    for v in missing:
        year = v.get("year", "")
        name_no_brand = v["name"].replace(v["brand"] + " ", "", 1)
        card = f'<div class="car-card">\n<a href="../vehicles/{v["slug"]}"><h3>{name_no_brand} ({year})</h3></a>\n<p>Class: {v["class"]} | PI: {v["pi"]}</p>\n</div>'
        new_cards += card

    # 找到 car-grid 结束位置: 最后一个 </div> 后紧跟 <h2> 或 </main>
    # 安全策略: 在 car-grid 区域内的最后一个 </div> 之前插入
    grid_start = html.find('<div class="car-grid">')
    if grid_start == -1:
        print(f"  SKIP {bf.name}: 找不到 car-grid")
        continue

    # 找到 car-grid 之后的第一个 <h2> 或 </main>
    after_grid = grid_start + len('<div class="car-grid">')
    next_section = re.search(r'<(h2|/main)', html[after_grid:])
    if next_section:
        grid_end = after_grid + next_section.start()
    else:
        grid_end = len(html)

    grid_section = html[grid_start:grid_end]
    # 在该段落的最后一个 </div> 之前插入
    last_div_close = grid_section.rfind('</div>')
    if last_div_close == -1:
        print(f"  SKIP {bf.name}: car-grid 结构异常")
        continue

    new_html = (
        html[:grid_start + last_div_close]
        + new_cards
        + html[grid_start + last_div_close:]
    )

    bf.write_text(new_html)
    names = [v["name"] for v in missing]
    print(f"  FIXED {bf.name}: +{len(missing)} — {names}")
    fixed += len(missing)

print(f"\n共修复 {fixed} 个漏车")
