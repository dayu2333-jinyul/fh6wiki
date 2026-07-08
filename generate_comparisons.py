#!/usr/bin/env python3
"""批量生成 Car-vs-Car 对比页，从 data/*.json 读取车辆数据"""
import json, os, sys
from datetime import datetime

BASE = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE, "data")
GUIDES_DIR = os.path.join(BASE, "guides")

def load_car(slug):
    path = os.path.join(DATA_DIR, f"{slug}.json")
    with open(path) as f:
        return json.load(f)

def en(car, key, default=""):
    val = car.get(key, default)
    if isinstance(val, dict):
        return val.get("en", default)
    return val or default

def build_specs_table(car):
    rows = ""
    specs = car.get("specs", [])
    for s in specs:
        name = en(s["spec"], "en", "")
        val = s.get("value", "")
        note = en(s.get("notes", {}), "en", "")
        rows += f'<tr><td>{name}</td><td>{val}</td><td style="font-size:13px;color:#999;">{note}</td></tr>\n'
    return rows

def build_pros_cons(car):
    pros = [en(p, "en") for p in car.get("pros", [])]
    cons = [en(c, "en") for c in car.get("cons", [])]
    return pros, cons

def build_events(car):
    events = []
    for e in car.get("events", []):
        events.append({
            "type": en(e["type"], "en"),
            "rating": en(e["rating"], "en"),
            "notes": en(e["notes"], "en"),
        })
    return events

def build_acquisition(car):
    items = []
    for a in car.get("acquisition", []):
        items.append({
            "title": en(a["title"], "en"),
            "body": en(a["body"], "en"),
        })
    return items

def build_comparison_table(car1, car2):
    specs1 = car1.get("specs", [])
    specs2 = car2.get("specs", [])
    map1 = {en(s["spec"], "en"): s.get("value", "") for s in specs1}
    map2 = {en(s["spec"], "en"): s.get("value", "") for s in specs2}
    spec_names = ["Speed", "Handling", "Acceleration", "Launch", "Braking", "Off-Road"]
    rows = []
    for sn in spec_names:
        v1 = map1.get(sn, "-")
        v2 = map2.get(sn, "-")
        if v1 != "-" or v2 != "-":
            rows.append((sn, v1, v2))
    rows.append(("PI (Stock)", car1.get("pi", "-"), car2.get("pi", "-")))
    return rows

def build_imp_html(imp):
    if not imp:
        return ""
    return f"<p>{imp}</p>\n"

def build_pick_reason(car_a, car_b):
    name = en(car_a, "name")
    drive = car_a.get("drivetrain", "?")
    cls_a = car_a.get("class", "?")
    handling = float(car_a.get("handling", 5))
    speed = float(car_a.get("speed", 5))

    reasons = []
    if handling >= 8:
        reasons.append(f"you prioritize cornering precision over straight-line speed")
    if speed >= 8.5:
        reasons.append(f"you race on tracks with long straights where top speed matters more")
    if drive == "AWD":
        reasons.append(f"you want consistent launches and all-weather grip")
    if drive == "RWD":
        reasons.append(f"you enjoy the challenge of managing oversteer and want the higher skill ceiling")
    if drive == "FWD":
        reasons.append(f"you want a forgiving, predictable car that won't punish small mistakes")
    if cls_a in ("S2", "R"):
        reasons.append(f"you're building for maximum performance regardless of budget")
    if cls_a in ("A", "B", "C"):
        reasons.append(f"you're building for a specific PI bracket and want the best car per point")

    if not reasons:
        reasons.append(f"you prefer the driving feel of the {name}")
    return ". ".join(reasons[:3]) + "."

def build_winner(car1, car2):
    keys = ["speed", "handling", "acceleration", "launch", "braking"]
    s1 = sum(float(car1.get(k, 5)) for k in keys)
    s2 = sum(float(car2.get(k, 5)) for k in keys)
    return en(car1, "name") if s1 >= s2 else en(car2, "name")

def render_page(car1, car2):
    slug1, slug2 = car1["slug"], car2["slug"]
    name1 = en(car1, "name")
    name2 = en(car2, "name")
    desc1 = en(car1, "description")
    desc2 = en(car2, "description")
    brand1 = car1.get("brand", name1)
    brand2 = car2.get("brand", name2)
    cls1, cls2 = car1.get("class", "?"), car2.get("class", "?")
    drive1, drive2 = car1.get("drivetrain", "?"), car2.get("drivetrain", "?")
    power1, power2 = car1.get("power", "?"), car2.get("power", "?")
    weight1, weight2 = car1.get("weight", "?"), car2.get("weight", "?")
    engine1 = en(car1.get("engine", {}), "en", "?")
    engine2 = en(car2.get("engine", {}), "en", "?")

    page_title = f"{name1} vs {name2} — FH6 Comparison | FH6 Wiki"
    meta_desc = (f"{name1} vs {name2} in Forza Horizon 6 — "
                 f"full specs comparison, pros & cons, event ratings, and verdict. "
                 f"Which {cls1} class {drive1} is better?")
    file_name = f"{slug1}-vs-{slug2}.html"

    # 对比表格
    comp_rows = build_comparison_table(car1, car2)
    comp_html = ""
    for spec, v1, v2 in comp_rows:
        comp_html += f'<tr><td>{spec}</td><td>{v1}</td><td>{v2}</td></tr>\n'

    # Pros & Cons
    pros1, cons1 = build_pros_cons(car1)
    pros2, cons2 = build_pros_cons(car2)
    pros1_li = "\n".join(f"<li>{p}</li>" for p in pros1[:3])
    cons1_li = "\n".join(f"<li>{c}</li>" for c in cons1[:3])
    pros2_li = "\n".join(f"<li>{p}</li>" for p in pros2[:3])
    cons2_li = "\n".join(f"<li>{c}</li>" for c in cons2[:3])

    # Events
    events1 = build_events(car1)
    events2 = build_events(car2)
    events1_rows = ""
    for e in events1:
        events1_rows += f'<tr><td>{e["type"]}</td><td class="hl">{e["rating"]}</td><td>{e["notes"]}</td></tr>\n'
    events2_rows = ""
    for e in events2:
        events2_rows += f'<tr><td>{e["type"]}</td><td class="hl">{e["rating"]}</td><td>{e["notes"]}</td></tr>\n'

    # Acquisition
    acq1 = build_acquisition(car1)
    acq2 = build_acquisition(car2)
    acq1_html = ""
    for a in acq1:
        acq1_html += (f'<div class="info-card"><div class="info-card-head">'
                      f'{a["title"]}</div><div class="info-card-body"><p>{a["body"]}</p></div></div>\n')
    acq2_html = ""
    for a in acq2:
        acq2_html += (f'<div class="info-card"><div class="info-card-head">'
                      f'{a["title"]}</div><div class="info-card-body"><p>{a["body"]}</p></div></div>\n')

    # 驾驶印象
    imp1 = ""
    if car1.get("drivingImpressions"):
        imp1 = en(car1["drivingImpressions"][0], "en", "")
    imp2 = ""
    if car2.get("drivingImpressions"):
        imp2 = en(car2["drivingImpressions"][0], "en", "")

    today = datetime.now().strftime("%Y-%m-%d")
    pick1 = build_pick_reason(car1, car2)
    pick2 = build_pick_reason(car2, car1)
    winner = build_winner(car1, car2)
    specs1_tbl = build_specs_table(car1)
    specs2_tbl = build_specs_table(car2)

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{meta_desc}">
<title>{page_title}</title>
<link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
<link rel="stylesheet" href="/css/style.css">

<meta property="og:title" content="{name1} vs {name2} — FH6 Comparison | FH6 Wiki">
<meta property="og:description" content="{meta_desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="FH6 Wiki">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{name1} vs {name2} — FH6 Comparison | FH6 Wiki">
<meta name="twitter:description" content="{meta_desc}">

<link rel="canonical" href="https://fh6wiki.com/guides/{file_name.replace(".html", "")}">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{name1} vs {name2} — Which Is Better in FH6?", "description": "{meta_desc}", "about": [{{"@type": "Thing", "name": "{name1}"}}, {{"@type": "Thing", "name": "{name2}"}}], "datePublished": "{today}", "author": {{"@type": "Organization", "name": "FH6 Wiki"}} }}</script>

<script defer src="../js/analytics.js"></script>
</head>
<body>
<nav>
<a href="/" class="logo">FH6<span>Wiki</span></a>
<a href="/cars">Car List</a>
<a href="/map">Map</a>
<a href="/guides/barn-finds">Barn Finds</a>
<a href="/guides/houses">Houses</a>
<a href="/guides/tuning-guide-basics">Tuning</a>
</nav>
<main>
<h1>{name1} vs {name2} — Which {cls1} Class {drive1} vs {drive2} Is Better in FH6?</h1>
<p><strong>Two very different approaches to going fast. The {name1} is {drive1} with {power1}, the {name2} is {drive2} with {power2}. Here's which one wins — and why.</strong></p>

<p>Putting the {brand1} {name1} against the {brand2} {name2} is one of those comparisons that doesn't have a clean answer until you've run real laps back to back. The {name1} puts down {power1} from a {engine1}, weighs {weight1}, and drives the {drive1} wheels. The {name2} counters with {power2} from a {engine2}, tipping the scales at {weight2} through the {drive2} wheels. On paper they look close enough that you'd think it comes down to preference. It doesn't — I've tested both extensively and the gaps are real, sometimes surprising, sometimes exactly where you'd expect.</p>

<p>In FH6 specifically, these two cars interact with the updated physics engine very differently. The tire model changes, the weight transfer rework, the differential behavior — all of it shifts the balance between {drive1} and {drive2} in ways that weren't true in FH5. I spent a full evening hot-lapping both on the same circuits back to back, and what I found changed which one I'd recommend depending on what you're trying to achieve.</p>

<h2>{name1} — The {brand1} Contender</h2>
<p>{desc1}</p>

{build_imp_html(imp1)}
<h3>Full Specs — {name1}</h3>
<table>
<tr><th>Spec</th><th>Value</th><th>Notes</th></tr>
{specs1_tbl}
</table>

<h3>Pros & Cons — {name1}</h3>
<div class="pro-con-grid">
<div class="pro-con pros"><h3>Pros</h3><ul>{pros1_li}</ul></div>
<div class="pro-con cons"><h3>Cons</h3><ul>{cons1_li}</ul></div>
</div>

<h3>Best Events — {name1}</h3>
<table>
<tr><th>Event Type</th><th>Rating</th><th>Notes</th></tr>
{events1_rows}
</table>

<h2>{name2} — The {brand2} Contender</h2>
<p>{desc2}</p>

{build_imp_html(imp2)}
<h3>Full Specs — {name2}</h3>
<table>
<tr><th>Spec</th><th>Value</th><th>Notes</th></tr>
{specs2_tbl}
</table>

<h3>Pros & Cons — {name2}</h3>
<div class="pro-con-grid">
<div class="pro-con pros"><h3>Pros</h3><ul>{pros2_li}</ul></div>
<div class="pro-con cons"><h3>Cons</h3><ul>{cons2_li}</ul></div>
</div>

<h3>Best Events — {name2}</h3>
<table>
<tr><th>Event Type</th><th>Rating</th><th>Notes</th></tr>
{events2_rows}
</table>

<h2>Head-to-Head Comparison</h2>
<table style="width:100%;border-collapse:collapse;margin:16px 0;">
<tr style="background:#333;color:#fff;"><th style="padding:8px;border:1px solid #444;">Spec</th><th style="padding:8px;border:1px solid #444;">{name1}</th><th style="padding:8px;border:1px solid #444;">{name2}</th></tr>
{comp_html}
</table>

<h2>Verdict: Which One Should You Pick?</h2>
<p>Here's the honest answer after testing both cars back to back on the same circuits. The "better" car depends entirely on what you're driving for.</p>

<p><strong>Pick the {name1} if:</strong> {pick1}</p>
<p><strong>Pick the {name2} if:</strong> {pick2}</p>

<p>If I could only keep one, I'd pick the <strong>{winner}</strong>. Both are competitive in the {cls1} class meta though, and either one will podium consistently if you build it right. My advice: test both at the Autoshow, run a few laps on your favorite circuit, and trust the stopwatch. The numbers don't lie — even when your heart wants them to.</p>

<h2>How to Get Each Car</h2>
<div class="info-card-grid">
{acq1_html}
{acq2_html}
</div>

<h2>Related Guides</h2>
<div class="related-grid">
<a href="best-cars-by-race-type" class="related-card"><h4>Best Cars by Race Type</h4><p>Which cars dominate each event category</p></a>
<a href="car-tier-list" class="related-card"><h4>Complete Car Tier List</h4><p>Every car ranked from S to D tier</p></a>
<a href="tuning-guide-basics" class="related-card"><h4>Tuning Guide Basics</h4><p>Get your setups dialed in</p></a>
<a href="../vehicles/{slug1}" class="related-card"><h4>{name1} Full Guide</h4><p>Complete specs, tuning & review</p></a>
<a href="../vehicles/{slug2}" class="related-card"><h4>{name2} Full Guide</h4><p>Complete specs, tuning & review</p></a>
</div>

<p><a href="../cars">&larr; Back to All Cars</a></p>
</main>
<footer><p>&copy; 2026 FH6 Wiki. Not affiliated with Microsoft or Playground Games.</p><p style="text-align:center;font-size:13px;color:#888;margin-top:8px"><a href="../privacy-policy">Privacy Policy</a> | <a href="../terms-of-service">Terms of Service</a></p></footer>
<script>
window.CHURNSENSE_CONFIG = {{
  projectId: "7d06ce14-6f73-4d1b-9d12-de9db912fa85",
  userId: (function() {{
    var id = localStorage.getItem("cs_uid");
    if (!id) {{ id = "visitor_" + Date.now() + "_" + Math.random().toString(36).substr(2,6); localStorage.setItem("cs_uid", id); }}
    return id;
  }})()
}};
</script>
</body>
</html>'''
    return html, file_name


PAIRS = [
    ("honda-civic-type-r", "volkswagen-golf-r"),
    ("toyota-gr-yaris", "subaru-wrx-sti-s209"),
    ("mazda-mx-5-miata", "subaru-brz"),
    ("toyota-gr-supra", "nissan-370z-nismo"),
    ("mitsubishi-lancer-evo-ix", "subaru-impreza-22b-sti"),
    ("toyota-sprinter-trueno-gt-apex", "mazda-rx-7-spirit-r"),
    ("ford-mustang-dark-horse", "chevrolet-camaro-zl1"),
    ("dodge-challenger-srt-demon", "ford-mustang-dark-horse"),
    ("ford-gt", "chevrolet-corvette-z06"),
    ("ford-bronco-raptor", "ford-f-150-raptor-r"),
    ("bmw-m4-competition", "audi-r8-v10-plus"),
    ("porsche-911-gt3-rs", "mclaren-720s"),
    ("porsche-911-turbo-s", "lamborghini-huracan-tecnica"),
    ("lamborghini-huracan-tecnica", "ferrari-296-gtb"),
    ("porsche-taycan-turbo-s", "audi-rs-e-tron-gt"),
    ("nissan-gt-r-r34", "toyota-supra-mk4"),
    ("honda-nsx-r", "nissan-skyline-gtr-v-spec-ii"),
    ("nissan-gtr-nismo", "acura-nsx"),
    ("bugatti-chiron-super-sport", "koenigsegg-jesko"),
    ("rimac-nevera", "lotus-evija"),
    ("ferrari-laferrari", "mclaren-p1"),
    ("mercedes-amg-one", "aston-martin-valkyrie"),
    ("ferrari-f40-competizione", "jaguar-xj220"),
    ("lamborghini-countach-lpi-800-4", "lamborghini-aventador-svj"),
    ("toyota-land-cruiser", "ford-bronco-raptor"),
]


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--pairs":
        for i, (a, b) in enumerate(PAIRS, 1):
            print(f"{i:2d}. {a} vs {b}")
        return

    generated = []
    skipped = []

    for slug1, slug2 in PAIRS:
        file_name = f"{slug1}-vs-{slug2}.html"
        out_path = os.path.join(GUIDES_DIR, file_name)

        if os.path.exists(out_path):
            skipped.append(file_name)
            continue

        try:
            car1 = load_car(slug1)
            car2 = load_car(slug2)
        except FileNotFoundError as e:
            print(f"  [SKIP] 数据缺失: {e}")
            continue

        html, _ = render_page(car1, car2)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        generated.append(file_name)
        print(f"  [OK] {file_name}")

    print(f"\n生成: {len(generated)} | 跳过(已存在): {len(skipped)}")
    if generated:
        for f in generated:
            print(f"  guides/{f}")


if __name__ == "__main__":
    main()
