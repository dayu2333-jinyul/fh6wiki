#!/usr/bin/env python3
"""
从 data/cars.json 批量生成所有车型 HTML 页面。
加新车型 = 在 data/cars.json 加一条 → python3 build_vehicles.py → 部署

用法:
  python3 build_vehicles.py              # 生成全部车型
  python3 build_vehicles.py --car acura-nsx  # 只生成指定车型
"""
import json, os, sys, argparse
from datetime import datetime

BASE = os.path.dirname(__file__)
VEHICLE_DIR = os.path.join(BASE, 'vehicles')


def rating_bar(value_str):
    """评分条 HTML"""
    try:
        v = float(value_str)
    except (ValueError, TypeError):
        return ''
    pct = v / 10 * 100
    color = '#4caf50' if v >= 8 else '#ff9800' if v >= 6 else '#f44336'
    return f'<div class="rating-bar"><div class="rating-fill" style="width:{pct}%;background:{color}"></div></div>'


def render_schema(car):
    """双 Schema: Article + Car"""
    slug = car['slug']
    name = car['name']
    desc = car.get('description', name)
    brand = car.get('brand', '')
    drivetrain = car.get('drivetrain', '')
    engine = car.get('engine', '')
    year = car.get('year', '2025')
    weight_val = car.get('weight', '0').replace(' kg', '').replace(',', '')
    img = car.get('image', f'{slug}.jpg')
    date = datetime.now().strftime('%Y-%m-%d')

    ratings = car.get('ratings', {})
    props = []
    for k in ['speed', 'handling', 'acceleration', 'launch', 'braking']:
        if k in ratings:
            props.append(f'''        {{
          "@type": "PropertyValue",
          "name": "{k.title()} Rating",
          "value": "{ratings[k]['value']}",
          "unitText": "out of 10"
        }}''')
    props_str = ',\n'.join(props)

    return f'''  <script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "headline": "{name} — FH6 Complete Guide",
      "description": "{desc}",
      "url": "https://fh6wiki.com/vehicles/{slug}.html",
      "about": {{
        "@type": "Car",
        "name": "{name}",
        "brand": {{ "@type": "Brand", "name": "{brand}" }},
        "productionDate": "{year}",
        "vehicleConfiguration": "{drivetrain}",
        "vehicleEngine": {{ "@type": "EngineSpecification", "name": "{engine}" }}
      }},
      "subjectOf": {{
        "@type": "VideoGame",
        "name": "Forza Horizon 6",
        "url": "https://fh6wiki.com",
        "gamePlatform": ["PC", "Xbox Series X|S", "PlayStation 5"],
        "playMode": ["SinglePlayer", "MultiPlayer"]
      }},
      "datePublished": "{date}",
      "dateModified": "{date}",
      "author": {{ "@type": "Person", "name": "Alex Chen", "url": "https://fh6wiki.com" }},
      "publisher": {{ "@type": "Organization", "name": "Alex Chen", "url": "https://fh6wiki.com" }}
    }},
    {{
      "@type": "Car",
      "name": "{name}",
      "brand": {{ "@type": "Brand", "name": "{brand}" }},
      "productionDate": "{year}",
      "vehicleConfiguration": "{drivetrain}",
      "vehicleEngine": {{ "@type": "EngineSpecification", "name": "{engine}" }},
      "weight": {{ "@type": "QuantitativeValue", "value": "{weight_val}", "unitCode": "KGM" }},
      "additionalProperty": [
{props_str}
      ]
    }}
  ]
}}
</script>'''


def build_page(car):
    slug = car['slug']
    name = car['name']
    desc = car.get('description', '')
    meta_desc = f"Forza Horizon 6 {name} — {car.get('power', '')}, {car.get('engine', '')}, {car.get('drivetrain', '')} — complete guide with specs, tuning setup, best events, and in-game review."
    brand = car.get('brand', '')
    cls = car.get('class', '')
    drivetrain = car.get('drivetrain', '')
    power = car.get('power', '')
    year = car.get('year', '')
    weight = car.get('weight', '')
    engine = car.get('engine', '')
    img = car.get('image', f'{slug}.jpg')

    # Schema
    schema = render_schema(car)

    # 评分表
    ratings = car.get('ratings', {})
    rating_order = ['speed', 'handling', 'acceleration', 'launch', 'braking', 'off_road', 'pi']
    rating_labels = {'off_road': 'Off-Road', 'pi': 'PI (Stock)'}
    ratings_rows = []
    for k in rating_order:
        if k not in ratings:
            continue
        r = ratings[k]
        label = rating_labels.get(k, k.title())
        bar = rating_bar(r['value'])
        note = r.get('note', '')
        ratings_rows.append(f'    <tr><td>{label}</td><td>{r["value"]}</td><td>{bar}{note}</td></tr>')
    ratings_html = '\n'.join(ratings_rows) if ratings_rows else '<tr><td colspan="3">No data available</td></tr>'

    # Pros & Cons
    pros = '\n'.join(f'        <li>{p}</li>' for p in car.get('pros', [])) or '        <li>No data available</li>'
    cons = '\n'.join(f'        <li>{c}</li>' for c in car.get('cons', [])) or '        <li>No data available</li>'

    # Tuning
    tuning = car.get('tuning', {})
    tuning_cards = ''
    if tuning:
        cards = []
        for key, kvs in tuning.items():
            card_name = key.replace('_', ' ').title().replace('And', '&')
            rows = '\n'.join(f'      <div class="kv-row"><span>{k}</span>{v}</div>' for k, v in kvs.items())
            cards.append(f'''    <div class="tuning-card">
      <h3>{card_name}</h3>
{rows}
    </div>''')
        tuning_cards = '\n'.join(cards)

    # Acquisition
    acq = car.get('acquisition', {})
    acq_cards = ''
    if acq:
        cards = []
        for method, note in acq.items():
            cards.append(f'''    <div class="info-card">
      <div class="info-card-head">{method.title()}</div>
      <div class="info-card-body"><p>{note}</p></div>
    </div>''')
        acq_cards = '\n'.join(cards)

    # Events
    events = car.get('events', [])
    events_rows = ''
    if events:
        rows = []
        for e in events:
            rows.append(f'    <tr><td>{e["type"]}</td><td class="hl">{e["tier"]}</td><td>{e["notes"]}</td></tr>')
        events_rows = '\n'.join(rows)

    # Map Locations
    map_locs = car.get('map_locations', [])
    map_html = ''
    if map_locs:
        cards = []
        for loc in map_locs:
            cards.append(f'''    <a href="{loc["url"]}" class="related-card">
      <h4>{loc["title"]}</h4>
      <p>{loc["desc"]}</p>
    </a>''')
        map_html = '\n'.join(cards)

    # Related Guides
    guides = car.get('related_guides', [])
    guides_html = ''
    if guides:
        cards = []
        for g in guides:
            cards.append(f'''    <a href="{g["url"]}" class="related-card">
      <h4>{g["title"]}</h4>
      <p>{g["desc"]}</p>
    </a>''')
        guides_html = '\n'.join(cards)

    # Similar Cars
    similar = [c for c in car.get('similar_cars', []) if not c.get('slug', '').startswith('../')]
    similar_html = ''
    if similar:
        cards = []
        for s in similar:
            cards.append(f'''    <a href="{s["slug"]}.html" class="related-card">
      <h4>{s["name"]}</h4>
      <p>{s["spec"]}</p>
    </a>''')
        similar_html = '\n'.join(cards)

    # 长文段落
    history = car.get('history', '')
    impressions = car.get('driving_impressions', '')
    upgrade = car.get('upgrade_guide', '')
    tips = car.get('driving_tips', '')

    # 按需渲染 section
    def section(title, content, wrap_p=True):
        if not content or not content.strip():
            return ''
        body = f'<p>{content}</p>' if wrap_p else content
        return f'\n<h2>{title}</h2>\n{body}'

    history_sec = section('Real Car History &amp; Background', history)
    impressions_sec = section('In-Depth Driving Impressions', impressions)
    upgrade_sec = section('Upgrade Path &amp; Build Guide', upgrade, wrap_p=False) if upgrade else ''
    tips_sec = section('Pro Driving Tips &amp; Techniques', tips, wrap_p=False) if tips else ''

    def block(title, content):
        if not content or not content.strip():
            return ''
        return f'''  <h2>{title}</h2>
  <div class="related-grid">
{content}
  </div>'''

    map_sec = block('Map Locations Where This Car Excels', map_html)
    similar_sec = block('Similar Cars', similar_html)

    # 各 section block
    tuning_sec = f'''  <h2>Best Tuning Setup</h2>
  <div class="tuning-grid">
{tuning_cards}
  </div>''' if tuning_cards else ''

    acq_sec = f'''  <h2>How to Get It</h2>
  <div class="info-card-grid">
{acq_cards}
  </div>''' if acq_cards else ''

    events_sec = f'''  <h2>Best Events For This Car</h2>
  <table>
    <tr><th>Event Type</th><th>Rating</th><th>Notes</th></tr>
{events_rows}
  </table>''' if events_rows else ''

    guides_sec = f'''  <h2>Related Guides</h2>
  <div class="related-grid">
{guides_html}
  </div>''' if guides_html else '''  <h2>Related Guides</h2>
  <div class="related-grid">
    <a href="../guides/drifting-tips.html" class="related-card">
      <h4>Drifting Tips &amp; Tricks</h4>
      <p>Get better at drifting in 10 minutes</p>
    </a>
    <a href="../guides/pr-stunts-guide.html" class="related-card">
      <h4>PR Stunts Guide</h4>
      <p>3-starring every Danger Sign, Speed Trap, and Speed Zone</p>
    </a>
    <a href="../guides/drag-racing-tips.html" class="related-card">
      <h4>Drag Racing Guide</h4>
      <p>Tune for the strip, not the circuit</p>
    </a>
  </div>'''

    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{meta_desc}">
  <title>{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki</title>
  <link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
  <link rel="stylesheet" href="../css/style.css">
{schema}
  <meta property="og:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:image" content="https://fh6wiki.com/images/vehicles/{img}">
  <meta property="og:url" content="https://fh6wiki.com/vehicles/{slug}.html">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Alex Chen">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="https://fh6wiki.com/images/vehicles/{img}">
	  <script defer src="../js/cookie-consent.js"></script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-3FCJB1YWCD"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-3FCJB1YWCD');
  </script>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1316615621382189" crossorigin="anonymous"></script>
</head>
<body>
<nav>
  <a href="../index.html" class="logo">FH6<span>Wiki</span></a>
  <a href="../cars.html">Car List</a>
  <a href="../map.html">Map</a>
  <a href="../guides.html">Guides</a>
  <a href="../compare-cars.html">Compare Cars</a>
  <a href="../compare.html">FH5 vs FH6</a>
  <a href="../requirements.html">Requirements</a>
</nav>

<div class="content">
  <div class="breadcrumb">
    <a href="../index.html">Home</a> &rsaquo;
    <a href="../cars.html">Car List</a> &rsaquo;
    {brand} &rsaquo; {name}
  </div>

  <div class="vehicle-hero">
    <div class="vehicle-hero-img"><img src="../images/vehicles/{img}" alt="{name}" loading="lazy" decoding="async"></div>
    <div class="vehicle-hero-info">
      <h1>{name}</h1>
      <p class="subtitle">{desc}</p>
      <div class="vehicle-stat-grid">
        <div class="vehicle-stat"><div class="stat-val">{cls}</div><div class="stat-label">Class</div></div>
        <div class="vehicle-stat"><div class="stat-val">{drivetrain}</div><div class="stat-label">Drivetrain</div></div>
        <div class="vehicle-stat"><div class="stat-val">{power}</div><div class="stat-label">Power</div></div>
        <div class="vehicle-stat"><div class="stat-val">{year}</div><div class="stat-label">Model Year</div></div>
        <div class="vehicle-stat"><div class="stat-val">{weight}</div><div class="stat-label">Weight</div></div>
        <div class="vehicle-stat"><div class="stat-val">{engine}</div><div class="stat-label">Engine</div></div>
      </div>
    </div>
  </div>

  <h2>Vehicle Specs</h2>
  <table>
    <tr><th>Spec</th><th>Value</th><th>Notes</th></tr>
{ratings_html}
  </table>

  <h2>Pros &amp; Cons</h2>
  <div class="pro-con-grid">
    <div class="pro-con pros">
      <h3>Pros</h3>
      <ul>
{pros}
      </ul>
    </div>
    <div class="pro-con cons">
      <h3>Cons</h3>
      <ul>
{cons}
      </ul>
    </div>
  </div>

{tuning_sec}

{acq_sec}

{events_sec}

{guides_sec}

{map_sec}
{history_sec}
{impressions_sec}
{upgrade_sec}
{tips_sec}
{similar_sec}

</div>

<footer>
  <p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.</p>
  <p style="margin-top:8px;font-size:13px"><a href="../privacy-policy">Privacy Policy</a> | <a href="../terms-of-service">Terms of Service</a></p>
</footer>
</body>
</html>'''
    return page


def main():
    parser = argparse.ArgumentParser(description='从 data/cars.json 生成车型 HTML 页面')
    parser.add_argument('--car', type=str, help='只生成指定车型 slug')
    args = parser.parse_args()

    cars_path = os.path.join(BASE, 'data', 'cars.json')
    if not os.path.exists(cars_path):
        print(f'❌ 找不到 {cars_path}，请先运行 extract_all_cars.py（确保输出到 data/cars.json）')
        sys.exit(1)

    with open(cars_path, 'r', encoding='utf-8') as f:
        all_cars = json.load(f)

    os.makedirs(VEHICLE_DIR, exist_ok=True)

    # 如果是 dict（keyed by slug），转 list
    if isinstance(all_cars, dict):
        cars_list = list(all_cars.values())
    else:
        cars_list = all_cars

    if args.car:
        cars_list = [c for c in cars_list if c['slug'] == args.car]
        if not cars_list:
            print(f'❌ 找不到车型: {args.car}')
            sys.exit(1)

    for car in cars_list:
        html = build_page(car)
        out_path = os.path.join(VEHICLE_DIR, f'{car["slug"]}.html')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f'✓ {car["name"]} → vehicles/{car["slug"]}.html')

    print(f'\n生成 {len(cars_list)} 个车型页到 vehicles/')
    print('下一步: cd ~/Desktop/sites/内容站/fh6wiki && CLOUDFLARE_API_TOKEN="xxx" npx wrangler pages deploy . --project-name=fh6wiki-site --branch=main --commit-dirty=true')


if __name__ == '__main__':
    main()
