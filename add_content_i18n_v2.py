#!/usr/bin/env python3
"""Add data-i18n to remaining pages: map, requirements, tools, compare, guides, contact, privacy."""
import os

BASE = '/Users/jin/Desktop/fh6wiki'

def process_map(html):
    mappings = [
        # Region cards - h3 and p
        ('<h3>Coastal Highway</h3>', '<h3 data-i18n="map_region_coastal">Coastal Highway</h3>'),
        ('<p>Sweeping ocean views and long straights for top-speed runs. Hidden beach access roads throughout.</p>', '<p data-i18n="map_region_coastal_desc">Sweeping ocean views and long straights for top-speed runs. Hidden beach access roads throughout.</p>'),
        ('<h3>Mountain Pass</h3>', '<h3 data-i18n="map_region_mountain">Mountain Pass</h3>'),
        ('<p>Tight switchbacks through alpine terrain. The best drifting roads in FH6 with dramatic elevation changes.</p>', '<p data-i18n="map_region_mountain_desc">Tight switchbacks through alpine terrain. The best drifting roads in FH6 with dramatic elevation changes.</p>'),
        ('<h3>Urban District</h3>', '<h3 data-i18n="map_region_urban">Urban District</h3>'),
        ('<p>Dense city grid with narrow streets, parking garages, and rooftop circuits. Street racing paradise.</p>', '<p data-i18n="map_region_urban_desc">Dense city grid with narrow streets, parking garages, and rooftop circuits. Street racing paradise.</p>'),
        ('<h3>Desert Basin</h3>', '<h3 data-i18n="map_region_desert">Desert Basin</h3>'),
        ('<p>Expansive dunes, dry riverbeds, and abandoned industrial sites. The most challenging off-road events.</p>', '<p data-i18n="map_region_desert_desc">Expansive dunes, dry riverbeds, and abandoned industrial sites. The most challenging off-road events.</p>'),
        ('<h3>Forest & Lakes</h3>', '<h3 data-i18n="map_region_forest">Forest & Lakes</h3>'),
        ('<p>Dense woodland with winding dirt trails and lakefront roads. A rally enthusiast&rsquo;s dream.</p>', '<p data-i18n="map_region_forest_desc">Dense woodland with winding dirt trails and lakefront roads. A rally enthusiast&rsquo;s dream.</p>'),
        ('<h3>Festival Hub</h3>', '<h3 data-i18n="map_region_hub">Festival Hub</h3>'),
        ('<p>The central hub: main festival stage, garage, auction house, and all customization shops.</p>', '<p data-i18n="map_region_hub_desc">The central hub: main festival stage, garage, auction house, and all customization shops.</p>'),
        # Barn table headers
        ('<tr><th>#</th><th>Car</th><th>Region</th><th>Hint</th></tr>',
         '<tr><th data-i18n="map_barn_th_num">#</th><th data-i18n="map_barn_th_car">Car</th><th data-i18n="map_barn_th_region">Region</th><th data-i18n="map_barn_th_hint">Hint</th></tr>'),
        # Map size table headers
        ('<tr><th>Game</th><th>Map Size (sq mi)</th><th>Roads (miles)</th></tr>',
         '<tr><th data-i18n="map_size_th_game">Game</th><th data-i18n="map_size_th_area">Map Size (sq mi)</th><th data-i18n="map_size_th_roads">Roads (miles)</th></tr>'),
        # PR stunts intro
        ('<p>FH6 features four types of PR stunts spread across all six regions. Completing them earns accolades, XP, and unlocks fast travel discounts.</p>',
         '<p data-i18n="map_stunts_desc">FH6 features four types of PR stunts spread across all six regions. Completing them earns accolades, XP, and unlocks fast travel discounts.</p>'),
        # Danger signs table headers
        ('<tr><th>#</th><th>Name</th><th>Region</th><th>Target (3★)</th></tr>',
         '<tr><th data-i18n="map_stunt_th_num">#</th><th data-i18n="map_stunt_th_name">Name</th><th data-i18n="map_stunt_th_region">Region</th><th data-i18n="map_stunt_th_target">Target (3★)</th></tr>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

def process_requirements(html):
    mappings = [
        # Console table headers
        ('<tr><th>Platform</th><th>Resolution</th><th>Target FPS</th><th>Features</th></tr>',
         '<tr><th data-i18n="req_console_th_platform">Platform</th><th data-i18n="req_console_th_resolution">Resolution</th><th data-i18n="req_console_th_fps">Target FPS</th><th data-i18n="req_console_th_features">Features</th></tr>'),
        # Storage notes (add data-i18n to <li> tags)
        ('<li><strong>SSD is mandatory</strong> &mdash; FH6 uses DirectStorage and cannot run on traditional HDDs.</li>',
         '<li data-i18n="req_note1"><strong>SSD is mandatory</strong> &mdash; FH6 uses DirectStorage and cannot run on traditional HDDs.</li>'),
        ('<li><strong>NVMe recommended</strong> for faster load times during fast travel and event restarts.</li>',
         '<li data-i18n="req_note2"><strong>NVMe recommended</strong> for faster load times during fast travel and event restarts.</li>'),
        ('<li><strong>DLSS 3.5 &amp; FSR 3.0</strong> supported on PC for improved frame rates.</li>',
         '<li data-i18n="req_note3"><strong>DLSS 3.5 &amp; FSR 3.0</strong> supported on PC for improved frame rates.</li>'),
        ('<li><strong>Ray tracing</strong> available on PC (Ultra) and console (Quality mode &mdash; 30 FPS with full RT at 4K).</li>',
         '<li data-i18n="req_note4"><strong>Ray tracing</strong> available on PC (Ultra) and console (Quality mode &mdash; 30 FPS with full RT at 4K).</li>'),
        ('<li><strong>Cross-platform play</strong> between Xbox, PS5 and PC (Steam).</li>',
         '<li data-i18n="req_note5"><strong>Cross-platform play</strong> between Xbox, PS5 and PC (Steam).</li>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

def process_tools(html):
    mappings = [
        # Calculator heading
        ('<h2 id="calculator">Performance Calculator</h2>',
         '<h2 id="calculator" data-i18n="tools_calc_heading">Performance Calculator</h2>'),
        # Calculator description
        ('<p>Compare speed, acceleration, handling, and braking stats across cars to find your best option for each race type.</p>',
         '<p data-i18n="tools_calc_desc">Compare speed, acceleration, handling, and braking stats across cars to find your best option for each race type.</p>'),
        # Car labels
        ('<div class="info-card-head">🚗 Car 1</div>',
         '<div class="info-card-head" data-i18n="tools_car1">🚗 Car 1</div>'),
        ('<div class="info-card-head">🚙 Car 2</div>',
         '<div class="info-card-head" data-i18n="tools_car2">🚙 Car 2</div>'),
        # Credits planner
        ('<h2 id="credits">Credits Planner</h2>',
         '<h2 id="credits" data-i18n="tools_credits_heading">Credits Planner</h2>'),
        ('<p>Estimate how many races you need to afford your dream car. Includes wheelspin odds and seasonal rewards.</p>',
         '<p data-i18n="tools_credits_desc">Estimate how many races you need to afford your dream car. Includes wheelspin odds and seasonal rewards.</p>'),
        # Coming soon
        ('<p style="color:#888;font-size:13px;margin-top:12px">📊 Full interactive calculator coming soon',
         '<p style="color:#888;font-size:13px;margin-top:12px" data-i18n="tools_calc_coming">📊 Full interactive calculator coming soon'),
        # Tune comparator
        ('<h2 id="tune">Tune Comparator</h2>',
         '<h2 id="tune" data-i18n="tools_tune_heading">Tune Comparator</h2>'),
        ('<p>Side-by-side comparison of popular tunes to find the best setup for your driving style. Includes telemetry and community ratings.</p>',
         '<p data-i18n="tools_tune_desc">Side-by-side comparison of popular tunes to find the best setup for your driving style. Includes telemetry and community ratings.</p>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

def process_compare(html):
    # Most compare content is already in en.json as existing keys
    # Just fix the breadcrumb if not already data-i18n'd
    return html

def process_guides(html):
    # Guide nav cards already in en.json
    return html

def process_contact(html):
    # Already handled in v1
    return html

def process_privacy(html):
    # Privacy page content - add data-i18n to main content paragraphs
    mappings = [
        ('<p>FH6Wiki ("we", "our", or "us") is a fan-made resource. This page describes our privacy practices.</p>',
         '<p data-i18n="privacy_intro">FH6Wiki ("we", "our", or "us") is a fan-made resource. This page describes our privacy practices.</p>'),
        ('<p>We collect minimal data: browser type, pages visited, time spent, and referral source — all anonymized.</p>',
         '<p data-i18n="privacy_collect_desc">We collect minimal data: browser type, pages visited, time spent, and referral source — all anonymized.</p>'),
        ('<p>We use cookies for Google Analytics, Google AdSense, and language preferences. No account required.</p>',
         '<p data-i18n="privacy_cookies_desc">We use cookies for Google Analytics, Google AdSense, and language preferences. No account required.</p>'),
        ('<p>Google Analytics (4th generation) for anonymized traffic analysis and Google AdSense for advertising. Both use cookies and may collect data per their own privacy policies.</p>',
         '<p data-i18n="privacy_third_desc">Google Analytics (4th generation) for anonymized traffic analysis and Google AdSense for advertising. Both use cookies and may collect data per their own privacy policies.</p>'),
        ('<p>We never sell data. Information is only shared with the third-party services above for site operations.</p>',
         '<p data-i18n="privacy_sharing_desc">We never sell data. Information is only shared with the third-party services above for site operations.</p>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

def main():
    processors = {
        'map.html': process_map,
        'requirements.html': process_requirements,
        'tools.html': process_tools,
        'compare.html': process_compare,
        'guides.html': process_guides,
        'contact.html': process_contact,
        'privacy-policy.html': process_privacy,
    }

    for name, processor in processors.items():
        filepath = os.path.join(BASE, name)
        if not os.path.exists(filepath):
            print(f"  {name}: NOT FOUND")
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            html = f.read()
        html = processor(html)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        count = html.count('data-i18n=')
        print(f"  {name}: {count} data-i18n attrs")

if __name__ == '__main__':
    main()
