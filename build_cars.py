#!/usr/bin/env python3
"""从 data/cars.json + templates/car-detail.html 生成 60 个车型静态 HTML 页"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(BASE, 'templates', 'car-detail.html')
DATA_PATH = os.path.join(BASE, 'data', 'cars.json')
OUT_DIR = os.path.join(BASE, 'vehicles')


def build_schema(car):
    """生成双 Schema (Article + Car) JSON-LD"""
    ratings_json = []
    for key, label in [('speed', 'Speed Rating'), ('handling', 'Handling Rating'),
                       ('acceleration', 'Acceleration Rating'), ('launch', 'Launch Rating'),
                       ('braking', 'Braking Rating'), ('off_road', 'Off-Road Rating')]:
        r = car['ratings'].get(key, {})
        if r.get('value'):
            ratings_json.append(
                f'{{"@type":"PropertyValue","name":"{label}","value":"{r["value"]}","unitText":"out of 10"}}')

    pi = car['ratings'].get('pi', {})
    if pi.get('value'):
        ratings_json.append(
            f'{{"@type":"PropertyValue","name":"Performance Index","value":"{pi["value"]}","unitText":"PI"}}')

    # 汽车 Schema 里的 weight
    weight_val = car.get('weight', '').replace(',', '').split(' ')[0]

    schema = f'''<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "headline": "{car['name']} — FH6 Complete Guide",
      "description": "{car['description']}",
      "url": "https://fh6wiki.com/vehicles/{car['slug']}.html",
      "about": {{
        "@type": "Car",
        "name": "{car['name']}",
        "brand": {{"@type": "Brand", "name": "{car['brand']}"}},
        "productionDate": "{car.get('year', '')}",
        "vehicleConfiguration": "{car.get('drivetrain', '')}",
        "vehicleEngine": {{"@type": "EngineSpecification", "name": "{car.get('engine', '')}"}},
        "weight": {{"@type": "QuantitativeValue", "value": "{weight_val}", "unitCode": "KGM"}},
        "additionalProperty": [
          {{"@type": "PropertyValue", "name": "FH6 Class", "value": "{car.get('class', '')}"}},
          {{"@type": "PropertyValue", "name": "Power", "value": "{car.get('power', '')}"}},
          {','.join(ratings_json)}
        ]
      }},
      "subjectOf": {{
        "@type": "VideoGame",
        "name": "Forza Horizon 6",
        "url": "https://fh6wiki.com",
        "gamePlatform": ["PC", "Xbox Series X|S", "PlayStation 5"],
        "playMode": ["SinglePlayer", "MultiPlayer"]
      }},
      "datePublished": "2025-06-15",
      "dateModified": "2025-06-15",
      "author": {{"@type": "Organization", "name": "FH6 Wiki", "url": "https://fh6wiki.com"}},
      "publisher": {{"@type": "Organization", "name": "FH6 Wiki", "url": "https://fh6wiki.com"}}
    }},
    {{
      "@type": "Car",
      "name": "{car['name']}",
      "brand": {{"@type": "Brand", "name": "{car['brand']}"}},
      "productionDate": "{car.get('year', '')}",
      "vehicleConfiguration": "{car.get('drivetrain', '')}",
      "vehicleEngine": {{"@type": "EngineSpecification", "name": "{car.get('engine', '')}"}},
      "weight": {{"@type": "QuantitativeValue", "value": "{weight_val}", "unitCode": "KGM"}},
      "additionalProperty": [
        {{"@type": "PropertyValue", "name": "FH6 Class", "value": "{car.get('class', '')}"}},
        {{"@type": "PropertyValue", "name": "Power", "value": "{car.get('power', '')}"}},
        {','.join(ratings_json)}
      ]
    }}
  ]
}}
</script>'''
    return schema


def build_spec_rows(car):
    """生成规格表行"""
    rows = []
    labels = {'speed': 'Speed', 'handling': 'Handling', 'acceleration': 'Acceleration',
              'launch': 'Launch', 'braking': 'Braking', 'off_road': 'Off-Road', 'pi': 'PI (Stock)'}
    for key, label in labels.items():
        r = car['ratings'].get(key, {})
        rows.append(f'    <tr><td>{label}</td><td>{r.get("value", "")}</td><td>{r.get("note", "")}</td></tr>')
    return '\n'.join(rows)


def build_tuning_cards(car):
    """生成调校卡片"""
    cards = []
    titles = {'tires_and_rims': 'Tires & Rims', 'tires_&_rims': 'Tires & Rims',
              'drivetrain': 'Drivetrain', 'suspension': 'Suspension',
              'aero_and_brakes': 'Aero & Brakes', 'aero_&_brakes': 'Aero & Brakes'}
    for key, title in titles.items():
        kv = car['tuning'].get(key, {})
        if not kv:
            continue
        rows = '\n'.join(
            f'      <div class="kv-row"><span>{k}</span>{v}</div>'
            for k, v in kv.items()
        )
        cards.append(f'''    <div class="tuning-card">
      <h3>{title}</h3>
{rows}
    </div>''')
    return '\n'.join(cards)


def build_acquisition_cards(car):
    """生成获取方式卡片"""
    cards = []
    titles = {'autoshow': 'Autoshow', 'seasonal': 'Seasonal', 'wheelspin': 'Wheelspin'}
    for key, title in titles.items():
        text = car['acquisition'].get(key, '')
        if not text:
            continue
        cards.append(f'''    <div class="info-card">
      <div class="info-card-head">{title}</div>
      <div class="info-card-body">
        <p>{text}</p>
      </div>
    </div>''')
    return '\n'.join(cards)


def build_event_rows(car):
    """生成赛事表行"""
    rows = []
    for ev in car.get('events', []):
        rows.append(
            f'    <tr><td>{ev["type"]}</td><td class="hl">{ev["tier"]}</td><td>{ev["notes"]}</td></tr>')
    return '\n'.join(rows)


def build_related_guides(car):
    """生成 Related Guides 块（HTML 或空）"""
    guides = car.get('related_guides', [])
    if not guides:
        return ''
    cards = []
    for g in guides:
        cards.append(f'''    <a href="{g["url"]}" class="related-card">
      <h4>{g["title"]}</h4>
      <p>{g["desc"]}</p>
    </a>''')
    return '''  <h2>Related Guides</h2>
  <div class="related-grid">
''' + '\n'.join(cards) + '\n  </div>'


def build_map_locations(car):
    """生成 Map Locations 块（HTML 或空）"""
    locs = car.get('map_locations', [])
    if not locs:
        return ''
    cards = []
    for loc in locs:
        cards.append(f'''    <a href="{loc["url"]}" class="related-card">
      <h4>{loc["title"]}</h4>
      <p>{loc["desc"]}</p>
    </a>''')
    return '''  <h2>Map Locations Where This Car Excels</h2>
  <div class="related-grid">
''' + '\n'.join(cards) + '\n  </div>'


def build_similar_cards(car):
    """生成同类车型卡片"""
    cards = []
    for s in car.get('similar_cars', []):
        cards.append(
            f'    <a href="{s["slug"]}.html" class="related-card">\n'
            f'      <h4>{s["name"]}</h4>\n'
            f'      <p>{s["spec"]}</p>\n'
            f'    </a>'
        )
    return '\n'.join(cards)


def build_car_page(car, template):
    """为单辆车生成完整 HTML"""
    # 简单替换
    html = template
    html = html.replace('{{NAME}}', car['name'])
    html = html.replace('{{SLUG}}', car['slug'])
    html = html.replace('{{BRAND}}', car['brand'])
    html = html.replace('{{DESCRIPTION}}', car['description'])
    html = html.replace('{{IMAGE}}', car.get('image', f"{car['slug']}.jpg"))
    html = html.replace('{{CLASS}}', car.get('class', ''))
    html = html.replace('{{DRIVETRAIN}}', car.get('drivetrain', ''))
    html = html.replace('{{POWER}}', car.get('power', ''))
    html = html.replace('{{YEAR}}', car.get('year', ''))
    html = html.replace('{{WEIGHT}}', car.get('weight', ''))
    html = html.replace('{{ENGINE}}', car.get('engine', ''))
    html = html.replace('{{HISTORY}}', car.get('history', ''))
    html = html.replace('{{DRIVING_IMPRESSIONS}}', car.get('driving_impressions', ''))
    html = html.replace('{{DRIVING_TIPS}}', car.get('driving_tips', ''))

    # 复杂替换（HTML 片段）
    html = html.replace('{{SCHEMA}}', build_schema(car))
    html = html.replace('{{SPEC_ROWS}}', build_spec_rows(car))
    html = html.replace('{{PROS_LIST}}', '\n        '.join(f'<li>{p}</li>' for p in car.get('pros', [])))
    html = html.replace('{{CONS_LIST}}', '\n        '.join(f'<li>{c}</li>' for c in car.get('cons', [])))
    html = html.replace('{{TUNING_CARDS}}', build_tuning_cards(car))
    html = html.replace('{{ACQUISITION_CARDS}}', build_acquisition_cards(car))
    html = html.replace('{{EVENT_ROWS}}', build_event_rows(car))
    html = html.replace('{{RELATED_GUIDES}}', build_related_guides(car))
    html = html.replace('{{MAP_LOCATIONS}}', build_map_locations(car))
    html = html.replace('{{UPGRADE_GUIDE}}', car.get('upgrade_guide', ''))
    html = html.replace('{{SIMILAR_CARDS}}', build_similar_cards(car))

    # 清理多余的空白行
    html = re.sub(r'\n{3,}', '\n\n', html)

    return html


def main():
    with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
        template = f.read()

    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        all_cars = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)
    count = 0
    for slug, car in all_cars.items():
        html = build_car_page(car, template)
        out_path = os.path.join(OUT_DIR, f'{slug}.html')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(html)
        count += 1
        print(f'  {slug}.html ({len(html)} bytes)')

    print(f'\n生成 {count} 个车型页 -> vehicles/')




def build_cars_list_html(all_cars):
    """生成 cars.html 中按品牌分组的车型表格"""
    # 按品牌分组
    brands = {}
    for slug, car in all_cars.items():
        brand = car['brand']
        if brand not in brands:
            brands[brand] = []
        brands[brand].append(car)
    
    tables = []
    for brand in sorted(brands.keys()):
        rows = []
        for car in sorted(brands[brand], key=lambda c: c['name']):
            rows.append(
                f'<tr><td><a href="vehicles/{car["slug"]}.html">{car["name"]}</a></td>'
                f'<td>{car.get("year", "")}</td><td>{car.get("class", "")}</td>'
                f'<td>{car.get("drivetrain", "")}</td></tr>'
            )
        table = (
            f'    <table><tr><th>Model</th><th>Year</th><th>Class</th><th>Drivetrain</th></tr>'
            + ''.join(rows) + '</table>'
        )
        tables.append(f'  <h3 id="{brand.lower()}">{brand}</h3>\n{table}')
    
    return '\n\n'.join(tables)


def build_sitemap(all_cars):
    """生成 sitemap.xml 中的车型页 URL"""
    urls = []
    for slug in all_cars:
        urls.append(
            f'  <url>\n'
            f'    <loc>https://fh6wiki.com/vehicles/{slug}.html</loc>\n'
            f'    <changefreq>weekly</changefreq>\n'
            f'    <priority>0.8</priority>\n'
            f'  </url>'
        )
    return '\n'.join(urls)


if __name__ == '__main__':
    import sys

    with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
        template = f.read()

    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        all_cars = json.load(f)

    if '--cars-list' in sys.argv:
        print(build_cars_list_html(all_cars))

    elif '--sitemap' in sys.argv:
        print(build_sitemap(all_cars))

    else:
        # 默认：生成全部车型页 + cars 列表 + sitemap
        os.makedirs(OUT_DIR, exist_ok=True)
        count = 0
        for slug, car in all_cars.items():
            html = build_car_page(car, template)
            out_path = os.path.join(OUT_DIR, f'{slug}.html')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(html)
            count += 1

        # 生成车型列表片段
        cars_list_html = build_cars_list_html(all_cars)
        list_path = os.path.join(BASE, 'data', '_cars_list.html')
        with open(list_path, 'w', encoding='utf-8') as f:
            f.write(cars_list_html)

        # 生成 sitemap 片段
        sitemap_urls = build_sitemap(all_cars)
        sitemap_path = os.path.join(BASE, 'data', '_sitemap_vehicles.xml')
        with open(sitemap_path, 'w', encoding='utf-8') as f:
            f.write(sitemap_urls)

        print(f'生成 {count} 个车型页 -> vehicles/')
        print(f'车型列表 -> data/_cars_list.html')
        print(f'Sitemap 片段 -> data/_sitemap_vehicles.xml')
