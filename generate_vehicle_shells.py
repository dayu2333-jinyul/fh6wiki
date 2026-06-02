#!/usr/bin/env python3
"""Generate thin vehicle HTML shells from JSON data — JS fills content, SEO meta stays in head."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
VEHICLES_DIR = Path(__file__).parent / "vehicles"


def gen_json_ld(v):
    name = v["name"]["en"]
    desc = v["description"]["en"][:200]
    brand = v["brand"]
    year = v["year"]
    drive = v["drivetrain"]
    engine = v["engine"]["en"]
    weight = v["weight"]
    cls = v["class"]
    power = v["power"]
    slug = v["slug"]
    image = v["image"]

    ratings = ""
    for key in ["speed", "handling", "acceleration", "launch", "braking", "offroad"]:
        val = v.get(key, "")
        if val:
            ratings += f',\n          {{"@type":"PropertyValue","name":"{key.title()} Rating","value":"{val}","unitText":"out of 10"}}'
    if v.get("pi"):
        ratings += f',\n          {{"@type":"PropertyValue","name":"Performance Index","value":"{v["pi"]}","unitText":"PI"}}'

    return f'''  <script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "headline": "{name} — FH6 Complete Guide",
      "description": "{desc}",
      "url": "https://fh6wiki.com/vehicles/{slug}",
      "about": {{
        "@type": "Car",
        "name": "{name}",
        "brand": {{"@type": "Brand", "name": "{brand}"}},
        "productionDate": "{year}",
        "vehicleConfiguration": "{drive}",
        "vehicleEngine": {{"@type": "EngineSpecification", "name": "{engine}"}},
        "weight": {{"@type": "QuantitativeValue", "value": "{weight.replace(' kg','').replace(',','')}", "unitCode": "KGM"}},
        "additionalProperty": [
          {{"@type": "PropertyValue", "name": "FH6 Class", "value": "{cls}"}},
          {{"@type": "PropertyValue", "name": "Power", "value": "{power}"}}{ratings}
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
      "name": "{name}",
      "brand": {{"@type": "Brand", "name": "{brand}"}},
      "productionDate": "{year}",
      "vehicleConfiguration": "{drive}",
      "vehicleEngine": {{"@type": "EngineSpecification", "name": "{engine}"}},
      "weight": {{"@type": "QuantitativeValue", "value": "{weight.replace(' kg','').replace(',','')}", "unitCode": "KGM"}},
      "additionalProperty": [
        {{"@type": "PropertyValue", "name": "FH6 Class", "value": "{cls}"}},
        {{"@type": "PropertyValue", "name": "Power", "value": "{power}"}}{ratings}
      ]
    }}
  ]
}}
</script>'''


NAV_HTML = '''<nav>
  <a href="../index" class="logo">FH6<span>Wiki</span></a>
  <button class="nav-toggle" id="navToggle" aria-label="Toggle menu" aria-expanded="false">
    <span></span><span></span><span></span>
  </button>
  <div class="nav-menu" id="navMenu">
    <a href="../index" data-nav="home" data-i18n="nav_home">Home</a>
    <a href="../cars" data-nav="cars" data-i18n="nav_car_list">Car List</a>
    <a href="../map" data-nav="map" data-i18n="nav_map">Map</a>
    <a href="../beginner-guide" data-nav="beginner" data-i18n="nav_beginner_guide">Beginner Guide</a>
    <a href="../guides" data-nav="guides" data-i18n="nav_guides">Guides</a>
    <a href="../compare-cars" data-nav="compare" data-i18n="nav_compare">Compare Cars</a>
    <a href="../download" data-nav="download" data-i18n="nav_download">Download</a>
    <a href="../requirements" data-nav="requirements" data-i18n="nav_requirements">Requirements</a>
    <a href="../tools" data-nav="tools" data-i18n="nav_tools">Tools</a>
    <a href="../faq" data-nav="faq" data-i18n="nav_faq">FAQ</a>
    <div class="lang-switcher">
      <button class="lang-toggle" onclick="var d=document.getElementById('langDropdown');d.classList.toggle('open');event.stopPropagation();" aria-label="Switch language">
        <span id="langFlag">&#x1F1FA;&#x1F1F8;</span> <span id="langLabel">English</span> <span class="arrow">&#x25BE;</span>
      </button>
      <div class="lang-dropdown" id="langDropdown">
        <span class="lang-option active" data-lang="en" data-flag="&#x1F1FA;&#x1F1F8;" data-label="English" onclick="fh6SwitchLang(this)">&#x1F1FA;&#x1F1F8; English</span>
        <span class="lang-option" data-lang="zh" data-flag="&#x1F1E8;&#x1F1F3;" data-label="&#x7B80;&#x4F53;&#x4E2D;&#x6587;" onclick="fh6SwitchLang(this)">&#x1F1E8;&#x1F1F3; &#x7B80;&#x4F53;&#x4E2D;&#x6587;</span>
        <span class="lang-option" data-lang="ja" data-flag="&#x1F1EF;&#x1F1F5;" data-label="&#x65E5;&#x672C;&#x8A9E;" onclick="fh6SwitchLang(this)">&#x1F1EF;&#x1F1F5; &#x65E5;&#x672C;&#x8A9E;</span>
        <span class="lang-option" data-lang="ko" data-flag="&#x1F1F0;&#x1F1F7;" data-label="&#xD55C;&#xAD6D;&#xC5B4;" onclick="fh6SwitchLang(this)">&#x1F1F0;&#x1F1F7; &#xD55C;&#xAD6D;&#xC5B4;</span>
        <span class="lang-option" data-lang="de" data-flag="&#x1F1E9;&#x1F1EA;" data-label="Deutsch" onclick="fh6SwitchLang(this)">&#x1F1E9;&#x1F1EA; Deutsch</span>
        <span class="lang-option" data-lang="es" data-flag="&#x1F1EA;&#x1F1F8;" data-label="Espa&#xF1;ol" onclick="fh6SwitchLang(this)">&#x1F1EA;&#x1F1F8; Espa&#xF1;ol</span>
        <span class="lang-option" data-lang="fr" data-flag="&#x1F1EB;&#x1F1F7;" data-label="Fran&#xE7;ais" onclick="fh6SwitchLang(this)">&#x1F1EB;&#x1F1F7; Fran&#xE7;ais</span>
        <span class="lang-option" data-lang="pt" data-flag="&#x1F1E7;&#x1F1F7;" data-label="Portugu&#xEA;s" onclick="fh6SwitchLang(this)">&#x1F1E7;&#x1F1F7; Portugu&#xEA;s</span>
      </div>
    </div>
  </div>
</nav>'''


def gen_html(v):
    name = v["name"]["en"]
    slug = v["slug"]
    image = v["image"]
    power = v["power"]
    engine = v["engine"]["en"]
    drive = v["drivetrain"]

    return f'''<!DOCTYPE html>
<html lang="en" data-page="vehicle">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Forza Horizon 6 {name} — {power}, {engine}, {drive} — complete guide with specs, tuning setup, best events, and in-game review.">
  <title>{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki</title>
  <link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
  <link rel="stylesheet" href="../css/style.css">
  <link rel="canonical" href="https://fh6wiki.com/vehicles/{slug}">
{gen_json_ld(v)}
  <meta property="og:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta property="og:description" content="Forza Horizon 6 {name} — {power}, {engine}, {drive} — complete guide with specs, tuning setup, best events, and in-game review.">
  <meta property="og:image" content="https://fh6wiki.com/images/vehicles/{image}">
  <meta property="og:url" content="https://fh6wiki.com/vehicles/{slug}">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="FH6 Wiki">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta name="twitter:description" content="Forza Horizon 6 {name} — {power}, {engine}, {drive} — complete guide with specs, tuning setup, best events, and in-game review.">
  <meta name="twitter:image" content="https://fh6wiki.com/images/vehicles/{image}">
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="preconnect" href="https://pagead2.googlesyndication.com">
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
<a class="skip-link" href="#content">Skip to content</a>

{NAV_HTML}

<div class="content" id="content">
  <div class="breadcrumb" id="breadcrumb"></div>
  <div class="vehicle-hero" id="vehicle-hero"></div>

  <h2 data-i18n="vehicle_sec_specs">Vehicle Specs</h2>
  <div id="content-specs"></div>

  <h2 data-i18n="vehicle_sec_pros_cons">Pros &amp; Cons</h2>
  <div id="content-pros-cons"></div>

  <h2 data-i18n="vehicle_sec_tuning">Best Tuning Setup</h2>
  <div id="content-tuning"></div>

  <h2 data-i18n="vehicle_sec_acquisition">How to Get It</h2>
  <div id="content-acquisition"></div>

  <h2 data-i18n="vehicle_sec_events">Best Events For This Car</h2>
  <div id="content-events"></div>

  <h2 data-i18n="vehicle_sec_related" id="h2-related">Related Guides</h2>
  <div id="content-related"></div>

  <h2 data-i18n="vehicle_sec_map" id="h2-map">Map Locations Where This Car Excels</h2>
  <div id="content-map"></div>

  <h2 data-i18n="vehicle_sec_history">Real Car History &amp; Background</h2>
  <div id="content-history"></div>

  <h2 data-i18n="vehicle_sec_driving">In-Depth Driving Impressions</h2>
  <div id="content-driving"></div>

  <h2 data-i18n="vehicle_sec_upgrade">Upgrade Path &amp; Build Guide</h2>
  <div id="content-upgrade"></div>

  <h2 data-i18n="vehicle_sec_tips">Pro Driving Tips &amp; Techniques</h2>
  <div id="content-tips"></div>

  <h2 data-i18n="vehicle_sec_similar">Similar Cars</h2>
  <div id="content-similar"></div>
</div>

<footer>
  <p data-i18n="vehicle_footer">FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.</p>
</footer>

<script src="../js/i18n.js"></script>
<script defer src="../js/ui.js"></script>
<script src="../js/vehicle-detail.js"></script>
<button class="back-to-top" id="backToTop" aria-label="Back to top">&#x2191;</button>
</body>
</html>'''


def main():
    files = sorted(DATA_DIR.glob("*.json"))
    for f in files:
        with open(f, "r", encoding="utf-8") as fp:
            v = json.load(fp)
        html = gen_html(v)
        out_path = VEHICLES_DIR / f"{f.stem}.html"
        out_path.write_text(html, encoding="utf-8")
        print(f"  OK: {f.stem}.html")
    print(f"\nDone: {len(files)} vehicle HTML shells generated")


if __name__ == "__main__":
    main()
