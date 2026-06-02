#!/usr/bin/env python3
"""Add data-i18n to hero sections, breadcrumbs, and h2 headings on all pages."""
import os, re, glob

BASE = '/Users/jin/Desktop/fh6wiki'

# Page-specific hero title/desc mappings
PAGE_HERO = {
    'cars.html': {
        'h1': ('cars_hero_title', 'FH6 Full Car List & Database'),
        'p': ('cars_hero_desc', 'Over 500 vehicles confirmed'),
        'breadcrumb': ('cars_breadcrumb', 'Car List'),
        'h2s': [
            ('cars_confirmed_manufacturers', 'Confirmed Manufacturers'),
            ('cars_types_heading', 'Car Types & Disciplines'),
            ('cars_classes_heading', 'Car Classes Explained'),
            ('cars_pass_heading', 'FH6 Car Pass & Premium Edition Cars'),
        ]
    },
    'map.html': {
        'h1': ('map_hero_title', 'FH6 Map — Complete Region Guide'),
        'p': ('map_hero_desc', 'The largest map in Forza Horizon history'),
        'breadcrumb': ('map_breadcrumb', 'Map'),
        'h2s': [
            ('map_regions_heading', 'Map Regions'),
            ('map_barn_heading', 'Barn Find Locations'),
            ('map_size_heading', 'FH6 Map Size Comparison'),
            ('map_stunts_heading', 'PR Stunt Locations'),
            ('map_collectibles_heading', 'Collectibles'),
            ('map_houses_heading', 'Player Houses'),
        ]
    },
    'guides.html': {
        'h1': ('guides_hero_title', 'FH6 Complete Guides'),
        'p': ('guides_hero_desc', 'Money farming, best cars by class'),
        'breadcrumb': ('guides_breadcrumb', 'Guides'),
        'h2s': [
            ('guides_money_heading', 'Credit Farming'),
            ('guides_xp_heading', 'XP & Influence'),
            ('guides_tierlist_heading', 'Best Cars by Class'),
            ('guides_beginner_heading', 'Beginner Tips'),
            ('guides_racetypes_heading', 'Race Types'),
            ('guides_tuning_heading', 'Tuning Basics'),
            ('guides_quick_tune_heading', 'Quick Tuning Reference'),
        ]
    },
    'compare.html': {
        'h1': ('compare_hero_title', "FH6 vs FH5 — What's New"),
        'p': ('compare_hero_desc', 'Every confirmed difference'),
        'breadcrumb': ('compare_breadcrumb', 'FH5 vs FH6'),
        'h2s': [
            ('compare_map_heading', 'Map — Bigger, More Diverse'),
            ('compare_cars_heading', 'Cars — Expanded Roster'),
            ('compare_gameplay_heading', 'Gameplay — What Plays Differently'),
            ('compare_easter_eggs_heading', 'Easter Eggs & Secrets'),
            ('compare_stunts_heading', 'PR Stunts — FH5 vs FH6'),
            ('compare_quick_heading', 'Quick Comparison'),
        ]
    },
    'download.html': {
        'h1': ('dl_hero_title', 'FH6 Download Guide — All Platforms'),
        'p': ('dl_hero_desc', 'Where and how to get Forza Horizon 6'),
        'breadcrumb': ('dl_breadcrumb', 'Download'),
        'h2s': [
            ('dl_quick_heading', 'Quick Comparison'),
            ('dl_xbox_heading', 'Xbox Series X|S'),
            ('dl_ps5_heading', 'PlayStation 5'),
            ('dl_steam_heading', 'Steam (PC)'),
            ('dl_pc_heading', 'PC Game Pass / Microsoft Store'),
            ('dl_save_heading', 'Save Safety & Transfer'),
        ]
    },
    'beginner-guide.html': {
        'h1': ('bg_hero_title', 'FH6 Beginner Guide — Start Your Forza Journey'),
        'p': ('bg_hero_desc', 'New to Forza Horizon?'),
        'breadcrumb': ('bg_breadcrumb', 'Beginner Guide'),
        'h2s': [
            ('bg_first_hour', 'Your First Hour in FH6'),
            ('bg_races_heading', 'Race Types Explained'),
            ('bg_credits_heading', 'How to Earn Credits Fast'),
            ('bg_classes_heading', 'Car Classes & When to Use Them'),
            ('bg_mistakes_heading', 'Common Beginner Mistakes'),
        ]
    },
    'tools.html': {
        'hero_badge': ('tools_hero_badge', '🔧 Interactive Tools'),
        'h1': ('tools_hero_title', 'FH6 Tools & Calculators'),
        'p': ('tools_hero_desc', 'Handy interactive tools'),
        'breadcrumb': ('tools_breadcrumb', 'Tools'),
        'h2s': [
            ('tools_calc_heading', 'Performance Calculator'),
            ('tools_credits_heading', 'Credits Planner'),
            ('tools_tune_heading', 'Tune Comparator'),
        ]
    },
    'faq.html': {
        'hero_badge': ('faq_hero_badge', '❓ FAQ'),
        'h1': ('faq_hero_title', 'FH6 FAQ — Frequently Asked Questions'),
        'p': ('faq_hero_desc', 'Quick answers to the most common questions'),
        'breadcrumb': ('faq_breadcrumb', 'FAQ'),
        'h2s': [
            ('faq_release_heading', 'Release & Platforms'),
            ('faq_gamepass_heading', 'Game Pass & Pricing'),
            ('faq_cars_heading', 'Cars & Gameplay'),
            ('faq_tech_heading', 'Technical'),
        ]
    },
    'requirements.html': {
        'h1': ('req_hero_title', 'FH6 System Requirements'),
        'p': ('req_hero_desc', 'Full hardware requirements'),
        'breadcrumb': ('req_breadcrumb', 'System Requirements'),
        'h2s': [
            ('req_pc_heading', 'PC Requirements'),
            ('req_console_heading', 'Console Performance'),
            ('req_storage_heading', 'Storage & Performance Notes'),
        ]
    },
    'contact.html': {
        'h1': ('contact_title', 'Contact Us'),
        'breadcrumb': ('contact_breadcrumb', 'Contact'),
        'h2s': [
            ('contact_email_heading', 'Email'),
            ('contact_contrib_heading', 'Content Contributions'),
            ('contact_ad_heading', 'Advertising'),
        ]
    },
    'privacy-policy.html': {
        'h1': ('privacy_title', 'Privacy Policy'),
        'breadcrumb': ('privacy_breadcrumb', 'Privacy Policy'),
        'h2s': [
            ('privacy_who_heading', 'Who We Are'),
            ('privacy_collect_heading', 'Information We Collect'),
            ('privacy_cookies_heading', 'Cookies'),
            ('privacy_third_heading', 'Third-Party Services'),
            ('privacy_sharing_heading', 'Data Sharing'),
            ('privacy_contact_heading', 'Contact'),
        ]
    },
}

def add_data_i18n(html, key, text, tag='h2', count=1):
    """Add data-i18n to the nth occurrence of a tag containing text."""
    pattern = f'<{tag}>{text}</{tag}>'
    replacement = f'<{tag} data-i18n="{key}">{text}</{tag}>'
    if count == 1:
        return html.replace(pattern, replacement)
    else:
        # Replace nth occurrence
        parts = html.split(pattern)
        if len(parts) > count:
            return pattern.join(parts[:count]) + replacement + pattern.join(parts[count:])
    return html

def process_file(filepath, name):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    page = PAGE_HERO.get(name)
    if not page:
        return

    # Hero h1 - find the first h1 in the hero/section-banner section
    if 'h1' in page:
        key, text = page['h1']
        # Match the specific h1 text
        escaped = text.replace("'", "\\'").replace('?', '\\?').replace('(', '\\(').replace(')', '\\)')
        # Use simple string replacement for exact match
        html = html.replace(f'<h1>{text}</h1>', f'<h1 data-i18n="{key}">{text}</h1>')

    # Hero p - first p after h1 in hero section
    if 'p' in page:
        key, text_fragment = page['p']
        # Find the hero paragraph (immediately after h1, before content div)
        # Look for <p>TEXT</p> in the hero section
        import re
        # Match the first <p>...</p> after <h1> in the hero section
        pattern = re.compile(r'(<section[^>]*>.*?<h1[^>]*>.*?</h1>\s*<p>)(.*?)(</p>)', re.DOTALL)
        match = pattern.search(html)
        if match:
            full_text = match.group(2)
            html = html.replace(
                f'<p>{full_text}</p>',
                f'<p data-i18n="{key}">{full_text}</p>'
            )

    # Hero badge
    if 'hero_badge' in page:
        key, text = page['hero_badge']
        html = html.replace(
            f'<div class="hero-badge">{text}</div>',
            f'<div class="hero-badge" data-i18n="{key}">{text}</div>'
        )

    # Breadcrumb - add key to the last breadcrumb text
    if 'breadcrumb' in page:
        key, text = page['breadcrumb']
        html = html.replace(
            f'&rsaquo; {text}</div>',
            f'&rsaquo; <span data-i18n="{key}">{text}</span></div>'
        )

    # H2 headings
    if 'h2s' in page:
        for key, text in page['h2s']:
            html = html.replace(
                f'<h2>{text}</h2>',
                f'<h2 data-i18n="{key}">{text}</h2>'
            )

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

def main():
    for name, page in PAGE_HERO.items():
        filepath = os.path.join(BASE, name)
        if os.path.exists(filepath):
            process_file(filepath, name)
            count = 0
            with open(filepath, 'r') as f:
                count = f.read().count('data-i18n=')
            print(f"  {name}: done ({count} i18n attrs)")
        else:
            print(f"  {name}: NOT FOUND")

if __name__ == '__main__':
    main()
