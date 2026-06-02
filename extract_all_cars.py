#!/usr/bin/env python3
"""从 60 个车型 HTML 页逆提取所有内容到 data/cars.json"""
import re, os, json, glob

VEHICLE_DIR = os.path.join(os.path.dirname(__file__), 'vehicles')
BASE = os.path.dirname(__file__)

def extract_h2_section(html, h2_text):
    pattern = re.compile(rf'<h2>{re.escape(h2_text)}</h2>')
    m = pattern.search(html)
    if not m:
        return ''
    start = m.end()
    next_m = re.search(r'<h2>|<footer>', html[start:])
    if next_m:
        end = start + next_m.start()
    else:
        end = len(html)
    return html[start:end].strip()

def extract_specs(html, slug):
    data = {"slug": slug}

    m = re.search(r'<h1>(.+?)</h1>', html)
    data['name'] = m.group(1).strip() if m else slug.replace('-', ' ').title()

    m = re.search(r'<p class="subtitle">(.+?)</p>', html)
    data['description'] = m.group(1).strip() if m else ''

    stat_vals = re.findall(r'<div class="stat-val">(.+?)</div>', html)
    if len(stat_vals) >= 6:
        data['class'] = stat_vals[0].strip()
        data['drivetrain'] = stat_vals[1].strip()
        data['power'] = stat_vals[2].strip()
        data['year'] = stat_vals[3].strip()
        data['weight'] = stat_vals[4].strip()
        data['engine'] = stat_vals[5].strip()

    m = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    if m:
        data['image'] = m.group(1).replace('https://fh6wiki.com/images/vehicles/', '')
    else:
        data['image'] = f'{slug}.jpg'

    m = re.search(r'<a href="\.\./cars\.html">Car List</a>\s*&rsaquo;\s*(.+?)\s*&rsaquo;', html)
    data['brand'] = m.group(1).strip() if m else data['name'].split(' ', 1)[0]

    # 评分表
    spec_rows = re.findall(
        r'<tr><td>(Speed|Handling|Acceleration|Launch|Braking|Off-Road|PI \(Stock\))</td>'
        r'<td>([\d.]+)</td>'
        r'<td>(.*?)</td>',
        html
    )
    data['ratings'] = {}
    for key, val, note in spec_rows:
        data['ratings'][key.lower().replace(' (stock)', '').replace('-', '_')] = {
            "value": val,
            "note": note.strip()
        }

    # Pros & Cons
    pros_section = extract_h2_section(html, 'Pros &amp; Cons')
    pros_ul = re.search(r'<div class="pro-con pros">.*?<ul>(.*?)</ul>', pros_section, re.DOTALL)
    cons_ul = re.search(r'<div class="pro-con cons">.*?<ul>(.*?)</ul>', pros_section, re.DOTALL)
    data['pros'] = re.findall(r'<li>(.+?)</li>', pros_ul.group(1)) if pros_ul else []
    data['cons'] = re.findall(r'<li>(.+?)</li>', cons_ul.group(1)) if cons_ul else []

    # Tuning
    tuning_section = extract_h2_section(html, 'Best Tuning Setup')
    data['tuning'] = {}
    for card in re.finditer(r'<h3>(.+?)</h3>(.*?)(?=<h3>|<h2>|</div>\s*</div>|\Z)', tuning_section, re.DOTALL):
        title = card.group(1).strip()
        body = card.group(2)
        kv = {}
        for row in re.finditer(r'<span>(.+?)</span>(.+?)(?=<div|$)', body):
            kv[row.group(1).strip()] = row.group(2).strip()
        key = title.lower().replace('&amp;', 'and').replace(' ', '_').replace('&', 'and')
        data['tuning'][key] = kv

    # Acquisition
    acq_section = extract_h2_section(html, 'How to Get It')
    data['acquisition'] = {}
    for card in re.finditer(r'<div class="info-card-head">(.+?)</div>\s*<div class="info-card-body">\s*<p>(.+?)</p>', acq_section):
        data['acquisition'][card.group(1).strip().lower()] = card.group(2).strip()

    # Best Events
    events_section = extract_h2_section(html, 'Best Events For This Car')
    data['events'] = []
    for row in re.finditer(r'<tr><td>(.+?)</td><td class="hl">(.+?)</td><td>(.+?)</td></tr>', events_section):
        data['events'].append({
            "type": row.group(1).strip(),
            "tier": row.group(2).strip(),
            "notes": row.group(3).strip()
        })

    # Related Guides (可选)
    guides_html = extract_h2_section(html, 'Related Guides')
    data['related_guides'] = []
    if guides_html:
        for card in re.finditer(r'<a href="(\.\./guides/[^"]+)"[^>]*>.*?<h4>(.+?)</h4>\s*<p>(.+?)</p>', guides_html, re.DOTALL):
            data['related_guides'].append({
                "url": card.group(1),
                "title": card.group(2).strip(),
                "desc": card.group(3).strip()
            })

    # Map Locations (可选)
    map_html = extract_h2_section(html, 'Map Locations Where This Car Excels')
    data['map_locations'] = []
    if map_html:
        for card in re.finditer(r'<a href="(\.\./map\.html[^"]*)"[^>]*>.*?<h4>(.+?)</h4>\s*<p>(.+?)</p>', map_html, re.DOTALL):
            data['map_locations'].append({
                "url": card.group(1),
                "title": card.group(2).strip(),
                "desc": card.group(3).strip()
            })

    # 长文段落
    history_html = extract_h2_section(html, 'Real Car History & Background')
    data['history'] = re.sub(r'</?p>', '', history_html).strip() if history_html else ''

    impressions_html = extract_h2_section(html, 'In-Depth Driving Impressions')
    data['driving_impressions'] = re.sub(r'</?p>', '', impressions_html).strip() if impressions_html else ''

    data['upgrade_guide'] = extract_h2_section(html, 'Upgrade Path & Build Guide')

    tips_html = extract_h2_section(html, 'Pro Driving Tips & Techniques')
    data['driving_tips'] = re.sub(r'</?p>', '', tips_html).strip() if tips_html else ''

    # Similar Cars
    similar_html = extract_h2_section(html, 'Similar Cars')
    data['similar_cars'] = []
    if similar_html:
        for card in re.finditer(r'<a href="([^"]+)"[^>]*>.*?<h4>(.+?)</h4>\s*<p>(.+?)</p>', similar_html, re.DOTALL):
            data['similar_cars'].append({
                "slug": card.group(1).replace('.html', ''),
                "name": card.group(2).strip(),
                "spec": card.group(3).strip()
            })

    return data


def main():
    all_cars = {}
    files = sorted(glob.glob(os.path.join(VEHICLE_DIR, '*.html')))
    for fp in files:
        slug = os.path.splitext(os.path.basename(fp))[0]
        with open(fp, 'r', encoding='utf-8') as f:
            html = f.read()
        car = extract_specs(html, slug)
        all_cars[slug] = car
        print(f'  {slug}: {car["name"]} ({len(car["pros"])}p/{len(car["cons"])}c, {len(car["events"])} events)')

    out_dir = os.path.join(BASE, 'data')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'cars.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(all_cars, f, indent=2, ensure_ascii=False)
    print(f'\n提取 {len(all_cars)} 辆车 -> data/cars.json')

    # 同步更新 js/car-data.json
    js_data = []
    for slug, c in all_cars.items():
        js_data.append({
            "slug": slug,
            "name": c["name"],
            "description": c["description"],
            "class": c.get("class", ""),
            "drivetrain": c.get("drivetrain", ""),
            "power": c.get("power", ""),
            "year": c.get("year", ""),
            "weight": c.get("weight", ""),
            "engine": c.get("engine", ""),
            "speed": c.get("ratings", {}).get("speed", {}).get("value", ""),
            "handling": c.get("ratings", {}).get("handling", {}).get("value", ""),
            "acceleration": c.get("ratings", {}).get("acceleration", {}).get("value", ""),
            "launch": c.get("ratings", {}).get("launch", {}).get("value", ""),
            "braking": c.get("ratings", {}).get("braking", {}).get("value", ""),
            "offroad": c.get("ratings", {}).get("off_road", {}).get("value", ""),
            "pi": c.get("ratings", {}).get("pi", {}).get("value", ""),
            "brand": c["brand"],
            "image": f"https://fh6wiki.com/images/vehicles/{c.get('image', slug + '.jpg')}"
        })
    js_out = os.path.join(BASE, 'js', 'car-data.json')
    with open(js_out, 'w', encoding='utf-8') as f:
        json.dump(js_data, f, indent=2, ensure_ascii=False)
    print(f'更新 js/car-data.json ({len(js_data)} 车)')


if __name__ == '__main__':
    main()
