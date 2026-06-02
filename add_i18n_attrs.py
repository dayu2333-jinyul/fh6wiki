#!/usr/bin/env python3
"""Add data-i18n attributes to all fh6wiki HTML pages."""
import os, re, glob

BASE = '/Users/jin/Desktop/fh6wiki'

# Text → i18n key mapping for shared elements
SHARED_MAP = {
    # Nav
    '>Car List<': '>Car List<i18n="nav_car_list"<',
    '>Map<': '>Map<i18n="nav_map"<',
    '>Beginner Guide<': '>Beginner Guide<i18n="nav_beginner_guide"<',
    '>Guides<': '>Guides<i18n="nav_guides"<',
    '>Download<': '>Download<i18n="nav_download"<',
    '>Requirements<': '>Requirements<i18n="nav_requirements"<',
    '>Tools<': '>Tools<i18n="nav_tools"<',
    '>FAQ<': '>FAQ<i18n="nav_faq"<',
    # Lang labels
    '>English<': '>English<i18n="lang_en"<',
    '>简体中文<': '>简体中文<i18n="lang_zh"<',
    '>日本語<': '>日本語<i18n="lang_ja"<',
    '>한국어<': '>한국어<i18n="lang_ko"<',
    '>Deutsch<': '>Deutsch<i18n="lang_de"<',
    '>Español<': '>Español<i18n="lang_es"<',
    '>Français<': '>Français<i18n="lang_fr"<',
    '>Português<': '>Português<i18n="lang_pt"<',
    # Footer
    '>Guides</h4>': '>Guides</h4 i18n="footer_guides_heading"<',
    '>Beginner Guide</a>': '>Beginner Guide</a i18n="footer_guides_beginner"<',
    '>Complete Guides</a>': '>Complete Guides</a i18n="footer_guides_complete"<',
    '>Best Cars by Class</a>': '>Best Cars by Class</a i18n="footer_guides_best_cars"<',
    '>Money Farming</a>': '>Money Farming</a i18n="footer_guides_money"<',
    '>Database</h4>': '>Database</h4 i18n="footer_db_heading"<',
    '>Car List</a>': '>Car List</a i18n="footer_db_cars"<',
    '>Map & Locations</a>': '>Map & Locations</a i18n="footer_db_map"<',
    '>FH5 vs FH6</a>': '>FH5 vs FH6</a i18n="footer_db_compare"<',
    '>Requirements</a>': '>Requirements</a i18n="footer_db_req"<',
    '>Explore</h4>': '>Explore</h4 i18n="footer_explore_heading"<',
    '>Tools</a>': '>Tools</a i18n="footer_explore_tools"<',
    '>Download</a>': '>Download</a i18n="footer_explore_download"<',
    '>FAQ</a>': '>FAQ</a i18n="footer_explore_faq"<',
    '>Contact</a>': '>Contact</a i18n="footer_explore_contact"<',
}

# Map of special key overrides for nav links (to avoid matching footer links first)
NAV_FIRST_MAP = {
    '<a href="cars.html">Car List</a>': '<a href="cars.html" data-i18n="nav_car_list">Car List</a>',
    '<a href="map.html">Map</a>': '<a href="map.html" data-i18n="nav_map">Map</a>',
    '<a href="beginner-guide.html">Beginner Guide</a>': '<a href="beginner-guide.html" data-i18n="nav_beginner_guide">Beginner Guide</a>',
    '<a href="guides.html">Guides</a>': '<a href="guides.html" data-i18n="nav_guides">Guides</a>',
    '<a href="download.html">Download</a>': '<a href="download.html" data-i18n="nav_download">Download</a>',
    '<a href="requirements.html">Requirements</a>': '<a href="requirements.html" data-i18n="nav_requirements">Requirements</a>',
    '<a href="tools.html">Tools</a>': '<a href="tools.html" data-i18n="nav_tools">Tools</a>',
    '<a href="faq.html">FAQ</a>': '<a href="faq.html" data-i18n="nav_faq">FAQ</a>',
}

# For footer, need exact anchors to avoid matching nav links
FOOTER_MAP = {
    '<a href="beginner-guide.html">Beginner Guide</a>': '<a href="beginner-guide.html" data-i18n="footer_guides_beginner">Beginner Guide</a>',
    '<a href="guides.html">Complete Guides</a>': '<a href="guides.html" data-i18n="footer_guides_complete">Complete Guides</a>',
    '<a href="guides.html#tierlist">Best Cars by Class</a>': '<a href="guides.html#tierlist" data-i18n="footer_guides_best_cars">Best Cars by Class</a>',
    '<a href="guides.html#money">Money Farming</a>': '<a href="guides.html#money" data-i18n="footer_guides_money">Money Farming</a>',
    '<a href="cars.html">Car List</a>': '<a href="cars.html" data-i18n="footer_db_cars">Car List</a>',
    '<a href="map.html">Map & Locations</a>': '<a href="map.html" data-i18n="footer_db_map">Map & Locations</a>',
    '<a href="compare.html">FH5 vs FH6</a>': '<a href="compare.html" data-i18n="footer_db_compare">FH5 vs FH6</a>',
    '<a href="requirements.html">Requirements</a>': '<a href="requirements.html" data-i18n="footer_db_req">Requirements</a>',
    '<a href="tools.html">Tools</a>': '<a href="tools.html" data-i18n="footer_explore_tools">Tools</a>',
    '<a href="download.html">Download</a>': '<a href="download.html" data-i18n="footer_explore_download">Download</a>',
    '<a href="faq.html">FAQ</a>': '<a href="faq.html" data-i18n="footer_explore_faq">FAQ</a>',
    '<a href="contact.html">Contact</a>': '<a href="contact.html" data-i18n="footer_explore_contact">Contact</a>',
}

def process_shared(html):
    """Add data-i18n to nav and footer shared across all pages."""
    # Nav links first (exact full anchor match)
    for old, new in NAV_FIRST_MAP.items():
        if old in html:
            html = html.replace(old, new)

    # Footer links (exact match, run after nav since different hrefs)
    for old, new in FOOTER_MAP.items():
        if old in html:
            html = html.replace(old, new)

    # Footer headings
    html = html.replace('<h4>Guides</h4>', '<h4 data-i18n="footer_guides_heading">Guides</h4>')
    html = html.replace('<h4>Database</h4>', '<h4 data-i18n="footer_db_heading">Database</h4>')
    html = html.replace('<h4>Explore</h4>', '<h4 data-i18n="footer_explore_heading">Explore</h4>')

    # Footer tagline
    html = html.replace(
        '<p>Your complete Forza Horizon 6 guide, database, and tools hub. Faster answers, cleaner layouts, fewer dead ends.</p>',
        '<p data-i18n="footer_tagline">Your complete Forza Horizon 6 guide, database, and tools hub. Faster answers, cleaner layouts, fewer dead ends.</p>'
    )

    # Footer disclaimer
    html = html.replace(
        '<p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft Corporation. Not affiliated with Playground Games or Microsoft.</p>',
        '<p data-i18n="footer_disclaimer">FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft Corporation. Not affiliated with Playground Games or Microsoft.</p>'
    )

    return html

def process_index(html):
    """Add data-i18n to index.html specific content."""
    # Hero
    html = html.replace(
        '<div class="hero-badge">🚀 Launches Late 2026</div>',
        '<div class="hero-badge" data-i18n="index_hero_badge">🚀 Launches Late 2026</div>'
    )
    html = html.replace(
        '<h1>Forza Horizon 6 — Complete Guide Hub</h1>',
        '<h1 data-i18n="index_hero_title">Forza Horizon 6 — Complete Guide Hub</h1>'
    )
    html = html.replace(
        '<p>Your #1 source for FH6 release date, full car list, map, download routes, beginner guides, tools and FAQ. Updated daily as new info drops.</p>',
        '<p data-i18n="index_hero_desc">Your #1 source for FH6 release date, full car list, map, download routes, beginner guides, tools and FAQ. Updated daily as new info drops.</p>'
    )

    # Quick Facts heading
    html = html.replace(
        '<h2>Quick Facts</h2>',
        '<h2 data-i18n="index_quick_facts">Quick Facts</h2>'
    )

    # Quick Fact labels and values
    fact_map = {
        '<div class="fact-label">Release Date</div>': 'index_fact_date_label',
        '<div class="fact-value">Late 2026</div>': 'index_fact_date_val',
        '<div class="fact-label">Platforms</div>': 'index_fact_platforms_label',
        '<div class="fact-value">Xbox &middot; PS5 &middot; PC</div>': 'index_fact_platforms_val',
        '<div class="fact-label">Total Cars</div>': 'index_fact_cars_label',
        '<div class="fact-value">500+</div>': 'index_fact_cars_val',
        '<div class="fact-label">Map Size</div>': 'index_fact_map_label',
        '<div class="fact-value">Largest Ever</div>': 'index_fact_map_val',
        '<div class="fact-label">Editions</div>': 'index_fact_editions_label',
        '<div class="fact-value">3 Editions</div>': 'index_fact_editions_val',
        '<div class="fact-label">Developer</div>': 'index_fact_dev_label',
        '<div class="fact-value">Playground Games</div>': 'index_fact_dev_val',
    }
    for old, key in fact_map.items():
        html = html.replace(old, old.replace('>', f' data-i18n="{key}">', 1))

    # Download section
    html = html.replace(
        '<h2>FH6 Download Routes: Xbox, PS5, Steam & PC</h2>',
        '<h2 data-i18n="index_dl_heading">FH6 Download Routes: Xbox, PS5, Steam & PC</h2>'
    )

    # Route section
    html = html.replace(
        '<h2>Start With These Three FH6 Routes</h2>',
        '<h2 data-i18n="index_routes_heading">Start With These Three FH6 Routes</h2>'
    )

    # Latest News
    html = html.replace(
        '<h2>Latest FH6 News & Updates</h2>',
        '<h2 data-i18n="index_news_heading">Latest FH6 News & Updates</h2>'
    )

    # Popular Guides
    html = html.replace(
        '<h2>Most Popular FH6 Guides & Walkthroughs</h2>',
        '<h2 data-i18n="index_guides_heading">Most Popular FH6 Guides & Walkthroughs</h2>'
    )

    # Tools section
    html = html.replace(
        '<h2>FH6 Interactive Tools & Calculators</h2>',
        '<h2 data-i18n="index_tools_heading">FH6 Interactive Tools & Calculators</h2>'
    )

    # FAQ section
    html = html.replace(
        '<h2>FH6 FAQ: Frequently Asked Questions</h2>',
        '<h2 data-i18n="index_faq_heading">FH6 FAQ: Frequently Asked Questions</h2>'
    )

    # Community section
    html = html.replace(
        '<h2>Join the FH6 Community</h2>',
        '<h2 data-i18n="index_community_heading">Join the FH6 Community</h2>'
    )

    return html

def process_page(html, page_name):
    """Generic page processing for hero + breadcrumb."""
    # Breadcrumb Home link
    html = html.replace(
        '<div class="breadcrumb"><a href="/">Home</a>',
        '<div class="breadcrumb"><a href="/" data-i18n="breadcrumb_home">Home</a>'
    )
    html = html.replace(
        '<div class="breadcrumb"><a href="index.html">Home</a>',
        '<div class="breadcrumb"><a href="index.html" data-i18n="breadcrumb_home">Home</a>'
    )
    return html

def main():
    files = sorted(glob.glob(os.path.join(BASE, '*.html')))

    for filepath in files:
        name = os.path.basename(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            html = f.read()

        # Apply shared modifications
        html = process_shared(html)

        # Apply breadcrumb fix
        html = process_page(html, name)

        # Page-specific (index has most content)
        if name == 'index.html':
            html = process_index(html)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"  {name}: done")

if __name__ == '__main__':
    main()
