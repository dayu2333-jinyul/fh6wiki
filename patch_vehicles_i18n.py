#!/usr/bin/env python3
"""Patch all vehicle HTML files to add i18n support (nav, data-i18n, scripts, etc.)."""
import re
from pathlib import Path

VEHICLES_DIR = Path(__file__).parent / "vehicles"

NEW_NAV = """<a class="skip-link" href="#content">Skip to content</a>

<nav>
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
</nav>"""

NEW_SCRIPTS = """<script src="../js/i18n.js"></script>
<script defer src="../js/ui.js"></script>
<button class="back-to-top" id="backToTop" aria-label="Back to top">&#x2191;</button>"""


def patch_file(filepath: Path) -> bool:
    html = filepath.read_text(encoding="utf-8")
    original = html

    # 1. Add data-page="vehicle" to <html>
    html = html.replace('<html lang="en">', '<html lang="en" data-page="vehicle">')

    # 2. Replace old nav (from `<nav>` to `</nav>` inclusive)
    html = re.sub(
        r"<nav>.*?</nav>",
        NEW_NAV,
        html,
        flags=re.DOTALL,
    )

    # 3. Wrap content in <div class="content" id="content">
    #    Old: <div class="content"> → <div class="content" id="content">
    html = html.replace('<div class="content">', '<div class="content" id="content">')

    # 4. Breadcrumb i18n
    html = html.replace(
        '<a href="../index">Home</a>',
        '<a href="../index" data-i18n="breadcrumb_home">Home</a>',
    )
    html = html.replace(
        '<a href="../cars">Car List</a>',
        '<a href="../cars" data-i18n="cars_breadcrumb">Car List</a>',
    )

    # 5. Stat labels with data-i18n
    stat_label_map = {
        '<div class="stat-label">Class</div>': '<div class="stat-label" data-i18n="cars_table_th_class">Class</div>',
        '<div class="stat-label">Drivetrain</div>': '<div class="stat-label" data-i18n="cars_th_drive">Drivetrain</div>',
        '<div class="stat-label">Power</div>': '<div class="stat-label" data-i18n="cars_th_power">Power</div>',
        '<div class="stat-label">Model Year</div>': '<div class="stat-label" data-i18n="vehicle_stat_year">Model Year</div>',
        '<div class="stat-label">Weight</div>': '<div class="stat-label" data-i18n="cars_th_weight">Weight</div>',
        '<div class="stat-label">Engine</div>': '<div class="stat-label" data-i18n="vehicle_stat_engine">Engine</div>',
    }
    for old, new in stat_label_map.items():
        html = html.replace(old, new)

    # 6. h2 headings with data-i18n
    h2_map = {
        "<h2>Vehicle Specs</h2>": '<h2 data-i18n="vehicle_sec_specs">Vehicle Specs</h2>',
        "<h2>Pros &amp; Cons</h2>": '<h2 data-i18n="vehicle_sec_pros_cons">Pros &amp; Cons</h2>',
        "<h2>Best Tuning Setup</h2>": '<h2 data-i18n="vehicle_sec_tuning">Best Tuning Setup</h2>',
        "<h2>How to Get It</h2>": '<h2 data-i18n="vehicle_sec_acquisition">How to Get It</h2>',
        "<h2>Best Events For This Car</h2>": '<h2 data-i18n="vehicle_sec_events">Best Events For This Car</h2>',
        "<h2>Related Guides</h2>": '<h2 data-i18n="vehicle_sec_related">Related Guides</h2>',
        "<h2>Map Locations Where This Car Excels</h2>": '<h2 data-i18n="vehicle_sec_map">Map Locations Where This Car Excels</h2>',
        "<h2>Real Car History &amp; Background</h2>": '<h2 data-i18n="vehicle_sec_history">Real Car History &amp; Background</h2>',
        "<h2>Real Car History & Background</h2>": '<h2 data-i18n="vehicle_sec_history">Real Car History & Background</h2>',
        "<h2>In-Depth Driving Impressions</h2>": '<h2 data-i18n="vehicle_sec_driving">In-Depth Driving Impressions</h2>',
        "<h2>Upgrade Path &amp; Build Guide</h2>": '<h2 data-i18n="vehicle_sec_upgrade">Upgrade Path &amp; Build Guide</h2>',
        "<h2>Upgrade Path & Build Guide</h2>": '<h2 data-i18n="vehicle_sec_upgrade">Upgrade Path & Build Guide</h2>',
        "<h2>Pro Driving Tips &amp; Techniques</h2>": '<h2 data-i18n="vehicle_sec_tips">Pro Driving Tips &amp; Techniques</h2>',
        "<h2>Pro Driving Tips & Techniques</h2>": '<h2 data-i18n="vehicle_sec_tips">Pro Driving Tips & Techniques</h2>',
        "<h2>Similar Cars</h2>": '<h2 data-i18n="vehicle_sec_similar">Similar Cars</h2>',
    }
    for old, new in h2_map.items():
        html = html.replace(old, new)

    # 7. Spec table header with data-i18n
    html = html.replace(
        "<tr><th>Spec</th><th>Value</th><th>Notes</th></tr>",
        '<tr><th data-i18n="vehicle_th_spec">Spec</th><th data-i18n="vehicle_th_value">Value</th><th data-i18n="vehicle_th_notes">Notes</th></tr>',
    )

    # 8. Pros/Cons h3 with data-i18n
    html = html.replace("<h3>Pros</h3>", '<h3 data-i18n="vehicle_label_pros">Pros</h3>')
    html = html.replace("<h3>Cons</h3>", '<h3 data-i18n="vehicle_label_cons">Cons</h3>')

    # 9. Event table header with data-i18n
    html = html.replace(
        "<tr><th>Event Type</th><th>Rating</th><th>Notes</th></tr>",
        '<tr><th data-i18n="vehicle_th_event">Event Type</th><th data-i18n="vehicle_th_rating">Rating</th><th data-i18n="vehicle_th_notes">Notes</th></tr>',
    )

    # 10. Footer with data-i18n
    html = html.replace(
        "<p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.</p>",
        '<p data-i18n="vehicle_footer">FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.</p>',
    )

    # 11. Replace old scripts/end of body with new scripts + back-to-top button
    # Old: </body> — inject scripts before it
    html = html.replace("</body>", f"{NEW_SCRIPTS}\n</body>")

    # 12. Fix OG URL: remove .html from og:url if present
    html = re.sub(
        r'(<meta property="og:url" content="https://fh6wiki\.com/vehicles/[^"]+)\.html(")',
        r"\1\2",
        html,
    )

    # 13. Fix canonical URL: remove .html if present
    html = re.sub(
        r'(<link rel="canonical" href="https://fh6wiki\.com/vehicles/[^"]+)\.html(")',
        r"\1\2",
        html,
    )

    if html != original:
        filepath.write_text(html, encoding="utf-8")
        return True
    return False


def main():
    files = sorted(VEHICLES_DIR.glob("*.html"))
    patched = 0
    skipped = 0
    for f in files:
        if patch_file(f):
            patched += 1
            print(f"  PATCHED: {f.name}")
        else:
            skipped += 1
            print(f"  SKIPPED: {f.name} (no changes)")
    print(f"\nDone: {patched} patched, {skipped} skipped, {len(files)} total")


if __name__ == "__main__":
    main()
