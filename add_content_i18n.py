#!/usr/bin/env python3
"""Add data-i18n to body content on all pages (FAQ, download, beginner guide, etc.)."""
import os, re

BASE = '/Users/jin/Desktop/fh6wiki'

def replace_first(pattern, replacement, html):
    """Replace first occurrence only."""
    if pattern not in html:
        return html
    return html.replace(pattern, replacement, 1)

def add_i18n_span(html, tag, text, key):
    """Wrap text content inside a tag with data-i18n."""
    old = f'<{tag}>{text}</{tag}>'
    new = f'<{tag} data-i18n="{key}">{text}</{tag}>'
    return html.replace(old, new, 1)

def add_i18n_to_element(html, element_html, key):
    """Add data-i18n attribute to an HTML element."""
    # Match the exact element and add data-i18n
    return html.replace(element_html, element_html.replace('>', f' data-i18n="{key}">', 1), 1)

# ── FAQ page ──
def process_faq(html):
    faq_map = [
        # Release & Platforms
        ('<div class="faq-q">When does Forza Horizon 6 release?</div>', 'faq_q1'),
        ('<div class="faq-a">Late 2026. Playground Games has not yet announced an exact date. Pre-orders are expected to open in mid-2026. The game was officially revealed at the Xbox Games Showcase.</div>', 'faq_a1'),
        ('<div class="faq-q">What platforms is FH6 on?</div>', 'faq_q2'),
        ('<div class="faq-a">Xbox Series X|S, PlayStation 5, and PC (Steam, Microsoft Store, PC Game Pass). This is the first Forza Horizon game on PlayStation.</div>', 'faq_a2'),
        ('<div class="faq-q">Is FH6 coming to Xbox One?</div>', 'faq_q3'),
        ('<div class="faq-a">No. Forza Horizon 6 is current-gen only (Xbox Series X|S, PS5, and PC). Xbox One is not supported.</div>', 'faq_a3'),
        ('<div class="faq-q">Will FH6 be available on cloud gaming?</div>', 'faq_q4'),
        ('<div class="faq-a">Yes, via Xbox Cloud Gaming (included with Game Pass Ultimate). You can play on phones, tablets, and lower-spec PCs through streaming.</div>', 'faq_a4'),
        # Game Pass & Pricing
        ('<div class="faq-q">Will FH6 be on Game Pass day one?</div>', 'faq_q5'),
        ('<div class="faq-a">Yes. Forza Horizon 6 will be available on Game Pass Ultimate and PC Game Pass on launch day at no extra cost.</div>', 'faq_a5'),
        ('<div class="faq-q">How much will FH6 cost?</div>', 'faq_q6'),
        ('<div class="faq-a">Pricing hasn\'t been announced, but expect ~$69.99 for Standard, ~$89.99 for Deluxe, and ~$99.99 for Premium Edition — consistent with FH5 pricing.</div>', 'faq_a6'),
        ('<div class="faq-q">What\'s in the Premium Edition?</div>', 'faq_q7'),
        ('<div class="faq-a">Base game + Car Pass (42 cars) + VIP Membership (2x credits) + Expansion Pass (2 major expansions) + early access (play 4 days before launch).</div>', 'faq_a7'),
        # Cars & Gameplay
        ('<div class="faq-q">How many cars are in FH6?</div>', 'faq_q8'),
        ('<div class="faq-a">Over 500 cars have been confirmed at launch, matching FH5\'s scale. More will be added through the Car Pass, seasonal rewards, and DLC expansions.</div>', 'faq_a8'),
        ('<div class="faq-q">Where is FH6 set?</div>', 'faq_q9'),
        ('<div class="faq-q">Is there cross-play between platforms?</div>', 'faq_q10'),
        ('<div class="faq-a">Yes. Full cross-play between Xbox, PS5, Steam, and PC (MS Store). You can race with friends regardless of their platform.</div>', 'faq_a10'),
        ('<div class="faq-q">Do saves transfer between platforms?</div>', 'faq_q11'),
        ('<div class="faq-a">Cross-save works between Xbox and MS Store PC. Steam saves are separate. PS5 saves are independent. No cross-save between Steam and Xbox.</div>', 'faq_a11'),
        # Technical
        ('<div class="faq-q">What are the FH6 system requirements?</div>', 'faq_q12'),
        ('<div class="faq-q">Is FH6 Steam Deck compatible?</div>', 'faq_q13'),
        ('<div class="faq-a">Yes, Steam Deck verified at launch. Targeting 40 FPS on Low settings, 30 FPS on Medium. Performance may vary on original Steam Deck vs OLED model.</div>', 'faq_a13'),
        ('<div class="faq-q">Does FH6 support steering wheels?</div>', 'faq_q14'),
        ('<div class="faq-a">Yes. All major wheel brands supported: Logitech (G920, G923, G Pro), Thrustmaster (T300, T-GT II, T818), Fanatec (CSL DD, Podium DD1/DD2), and Moza Racing.</div>', 'faq_a14'),
        ('<div class="faq-q">How much storage does FH6 need?</div>', 'faq_q15'),
        ('<div class="faq-a">Approximately 130 GB on all platforms. An SSD is required — the game will not run on a traditional hard drive.</div>', 'faq_a15'),
    ]
    for old_html, key in faq_map:
        if old_html in html:
            new_html = old_html.replace('<div class="faq-q">', f'<div class="faq-q" data-i18n="{key}">', 1)
            new_html = new_html.replace('<div class="faq-a">', f'<div class="faq-a" data-i18n="{key}">', 1)
            html = html.replace(old_html, new_html, 1)
    return html

# ── Download page ──
def process_download(html):
    mappings = [
        # Hero badge
        ('<div class="hero-badge">📥 Download & Pre-Order</div>',
         '<div class="hero-badge" data-i18n="dl_hero_badge">📥 Download & Pre-Order</div>'),
        # Quick comparison table headers
        ('<tr><th>Platform</th><th>Store</th><th>Game Pass</th><th>Pre-order</th><th>Save Transfer</th></tr>',
         '<tr><th data-i18n="dl_th_platform">Platform</th><th data-i18n="dl_th_store">Store</th><th data-i18n="dl_th_gamepass">Game Pass</th><th data-i18n="dl_th_preorder">Pre-order</th><th data-i18n="dl_th_save">Save Transfer</th></tr>'),
        # Xbox h2
        ('<h2 id="xbox">Xbox Series X|S</h2>',
         '<h2 id="xbox" data-i18n="dl_xbox_heading">Xbox Series X|S</h2>'),
        # Edition cards
        ('<div class="info-card-head">🎮 Standard Edition</div>',
         '<div class="info-card-head" data-i18n="dl_edition_standard">🎮 Standard Edition</div>'),
        ('<div class="info-card-body"><p>Base game. Available on Game Pass Ultimate day one. Pre-order for exclusive in-game bonus car.</p></div>',
         '<div class="info-card-body"><p data-i18n="dl_edition_standard_desc">Base game. Available on Game Pass Ultimate day one. Pre-order for exclusive in-game bonus car.</p></div>'),
        ('<div class="info-card-head">🏆 Deluxe Edition</div>',
         '<div class="info-card-head" data-i18n="dl_edition_deluxe">🏆 Deluxe Edition</div>'),
        ('<div class="info-card-body"><p>Base game + Car Pass (42 cars). Includes Welcome Pack with 5 pre-tuned cars and bonus credits.</p></div>',
         '<div class="info-card-body"><p data-i18n="dl_edition_deluxe_desc">Base game + Car Pass (42 cars). Includes Welcome Pack with 5 pre-tuned cars and bonus credits.</p></div>'),
        ('<div class="info-card-head">👑 Premium Edition</div>',
         '<div class="info-card-head" data-i18n="dl_edition_premium">👑 Premium Edition</div>'),
        ('<div class="info-card-body"><p>Everything in Deluxe + VIP Membership (2x credits), Expansion Pass (2 expansions), and early access.</p></div>',
         '<div class="info-card-body"><p data-i18n="dl_edition_premium_desc">Everything in Deluxe + VIP Membership (2x credits), Expansion Pass (2 expansions), and early access.</p></div>'),
        # PS5 paragraph
        ('<p>Forza Horizon 6 is the first in the series to launch on PlayStation. Available via <strong>PS Store</strong> with all three editions (Standard, Deluxe, Premium).</p>',
         '<p data-i18n="dl_ps5_desc">Forza Horizon 6 is the first in the series to launch on PlayStation. Available via <strong>PS Store</strong> with all three editions (Standard, Deluxe, Premium).</p>'),
        # Spec card headers
        ('<div class="spec-header" style="background:#1a3a50;color:#fff">PS5 Performance</div>',
         '<div class="spec-header" style="background:#1a3a50;color:#fff" data-i18n="dl_ps5_perf">PS5 Performance</div>'),
        ('<div class="spec-header" style="background:#1a1a3a;color:#fff">PS5 Pro Performance</div>',
         '<div class="spec-header" style="background:#1a1a3a;color:#fff" data-i18n="dl_ps5pro_perf">PS5 Pro Performance</div>'),
        # Spec labels
        ('<span class="label">Resolution</span>', '<span class="label" data-i18n="spec_label_resolution">Resolution</span>'),
        ('<span class="label">Framerate</span>', '<span class="label" data-i18n="spec_label_framerate">Framerate</span>'),
        ('<span class="label">Storage</span>', '<span class="label" data-i18n="spec_label_storage">Storage</span>'),
        ('<span class="label">DualSense</span>', '<span class="label" data-i18n="spec_label_dualsense">DualSense</span>'),
        ('<span class="label">Ray Tracing</span>', '<span class="label" data-i18n="spec_label_raytracing">Ray Tracing</span>'),
        # Steam section
        ('<h2 id="steam">Steam (PC)</h2>',
         '<h2 id="steam" data-i18n="dl_steam_heading">Steam (PC)</h2>'),
        # PC Game Pass section
        ('<h2 id="pc">PC Game Pass / Microsoft Store</h2>',
         '<h2 id="pc" data-i18n="dl_pc_heading">PC Game Pass / Microsoft Store</h2>'),
        # Save cards
        ('<div class="info-card-head">☁️ Xbox ↔ PC (MS Store)</div>',
         '<div class="info-card-head" data-i18n="dl_save_xbox_pc">☁️ Xbox ↔ PC (MS Store)</div>'),
        ('<div class="info-card-body"><p>Automatic cloud save sync. Play on Xbox, continue on PC. No manual transfer needed.</p></div>',
         '<div class="info-card-body"><p data-i18n="dl_save_xbox_pc_desc">Automatic cloud save sync. Play on Xbox, continue on PC. No manual transfer needed.</p></div>'),
        ('<div class="info-card-head">⚠️ Steam Save Warning</div>',
         '<div class="info-card-head" data-i18n="dl_save_steam_warn">⚠️ Steam Save Warning</div>'),
        ('<div class="info-card-body"><p>Steam saves are NOT shared with Xbox/MS Store. If you own both versions, your progress stays separate.</p></div>',
         '<div class="info-card-body"><p data-i18n="dl_save_steam_warn_desc">Steam saves are NOT shared with Xbox/MS Store. If you own both versions, your progress stays separate.</p></div>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

# ── Beginner Guide page ──
def process_beginner(html):
    mappings = [
        # Hero badge
        ('<div class="hero-badge">🎓 Start Here</div>',
         '<div class="hero-badge" data-i18n="bg_hero_badge">🎓 Start Here</div>'),
        # Tip cards
        ('<div class="tip-text"><strong>Pick any starter car — you can\'t go wrong.</strong> Unlike older Forza games, FH6 gives you strong starter options in every class. Pick what looks fun, not what a tier list says.</div>',
         '<div class="tip-text" data-i18n="bg_tip1">Pick any starter car — you can\'t go wrong. Unlike older Forza games, FH6 gives you strong starter options in every class. Pick what looks fun, not what a tier list says.</div>'),
        ('<div class="tip-text"><strong>Complete the initial showcase events first.</strong> These unlock the main festival sites and give you a feel for different race types. Don\'t skip the tutorial — it hands you free cars.</div>',
         '<div class="tip-text" data-i18n="bg_tip2">Complete the initial showcase events first. These unlock the main festival sites and give you a feel for different race types. Don\'t skip the tutorial — it hands you free cars.</div>'),
        ('<div class="tip-text"><strong>Don\'t spend credits immediately.</strong> The game throws free cars at you in the first few hours. Save your credits until you understand what you actually need.</div>',
         '<div class="tip-text" data-i18n="bg_tip3">Don\'t spend credits immediately. The game throws free cars at you in the first few hours. Save your credits until you understand what you actually need.</div>'),
        ('<div class="tip-text"><strong>Adjust difficulty to your comfort.</strong> Start with Average or Above Average. You can change it anytime. The difficulty bonus means more credits, but winning > losing with a bonus.</div>',
         '<div class="tip-text" data-i18n="bg_tip4">Adjust difficulty to your comfort. Start with Average or Above Average. You can change it anytime. The difficulty bonus means more credits, but winning > losing with a bonus.</div>'),
        # Race type cards
        ('<h3>🛣️ Road Racing</h3>', '<h3 data-i18n="bg_races_road">🛣️ Road Racing</h3>'),
        ('<p data-i18n="bg_races_road_desc">Standard tarmac racing on paved roads. Good all-around cars work here. The most common event type.</p>', '<p data-i18n="bg_races_road_desc">Standard tarmac racing on paved roads. Good all-around cars work here. The most common event type.</p>'),
        ('<span class="rt-tag">Most Common</span>', '<span class="rt-tag" data-i18n="bg_races_road_tag">Most Common</span>'),
        ('<h3>🏔️ Dirt Racing</h3>', '<h3 data-i18n="bg_races_dirt">🏔️ Dirt Racing</h3>'),
        ('<p data-i18n="bg_races_dirt_desc">Off-road on loose surfaces. Rally cars and off-road vehicles dominate. Different handling model from road racing.</p>', '<p data-i18n="bg_races_dirt_desc">Off-road on loose surfaces. Rally cars and off-road vehicles dominate. Different handling model from road racing.</p>'),
        ('<span class="rt-tag">Rally Cars Best</span>', '<span class="rt-tag" data-i18n="bg_races_dirt_tag">Rally Cars Best</span>'),
        ('<h3>🌵 Cross Country</h3>', '<h3 data-i18n="bg_races_cross">🌵 Cross Country</h3>'),
        ('<p data-i18n="bg_races_cross_desc">Open terrain with jumps and obstacles. SUVs and trucks recommended. The most chaotic and fun for beginners.</p>', '<p data-i18n="bg_races_cross_desc">Open terrain with jumps and obstacles. SUVs and trucks recommended. The most chaotic and fun for beginners.</p>'),
        ('<span class="rt-tag">SUVs & Trucks</span>', '<span class="rt-tag" data-i18n="bg_races_cross_tag">SUVs & Trucks</span>'),
        ('<h3>🏁 Street Scene</h3>', '<h3 data-i18n="bg_races_street">🏁 Street Scene</h3>'),
        ('<p data-i18n="bg_races_street_desc">Nighttime street racing with traffic. Higher risk, higher reward. No rewinds in some events.</p>', '<p data-i18n="bg_races_street_desc">Nighttime street racing with traffic. Higher risk, higher reward. No rewinds in some events.</p>'),
        ('<span class="rt-tag">High Risk</span>', '<span class="rt-tag" data-i18n="bg_races_street_tag">High Risk</span>'),
        # Credits table headers
        ('<tr><th>Method</th><th>Credits / Hour</th><th>Difficulty</th><th>Best For</th></tr>',
         '<tr><th data-i18n="bg_credits_th_method">Method</th><th data-i18n="bg_credits_th_per_hour">Credits / Hour</th><th data-i18n="bg_credits_th_diff">Difficulty</th><th data-i18n="bg_credits_th_best">Best For</th></tr>'),
        # Class cards
        ('<div class="info-card-head">🟤 D Class (100-500)</div>',
         '<div class="info-card-head" data-i18n="bg_class_d">🟤 D Class (100-500)</div>'),
        ('<p>Classic cars, starter vehicles. Slow but great for learning tracks without assists. Use in early game.</p>',
         '<p data-i18n="bg_class_d_desc">Classic cars, starter vehicles. Slow but great for learning tracks without assists. Use in early game.</p>'),
        ('<div class="info-card-head">🟢 C Class (501-600)</div>',
         '<div class="info-card-head" data-i18n="bg_class_c">🟢 C Class (501-600)</div>'),
        ('<p>Solid early-game cars. Good handling, manageable speed. Ideal for learning manual shifting.</p>',
         '<p data-i18n="bg_class_c_desc">Solid early-game cars. Good handling, manageable speed. Ideal for learning manual shifting.</p>'),
        ('<div class="info-card-head">🔵 B Class (601-700)</div>',
         '<div class="info-card-head" data-i18n="bg_class_b">🔵 B Class (601-700)</div>'),
        ('<p>The sweet spot for most players. Fast enough to be fun, controllable enough to not crash constantly.</p>',
         '<p data-i18n="bg_class_b_desc">The sweet spot for most players. Fast enough to be fun, controllable enough to not crash constantly.</p>'),
        ('<div class="info-card-head">🟡 A Class (701-800)</div>',
         '<div class="info-card-head" data-i18n="bg_class_a">🟡 A Class (701-800)</div>'),
        ('<p>Performance cars. Rewards good driving but punishes mistakes. Most online racing happens here.</p>',
         '<p data-i18n="bg_class_a_desc">Performance cars. Rewards good driving but punishes mistakes. Most online racing happens here.</p>'),
        ('<div class="info-card-head">🟠 S1 Class (801-900)</div>',
         '<div class="info-card-head" data-i18n="bg_class_s1">🟠 S1 Class (801-900)</div>'),
        ('<p>Supercars. Very fast, requires quick reflexes. Not recommended for your first week.</p>',
         '<p data-i18n="bg_class_s1_desc">Supercars. Very fast, requires quick reflexes. Not recommended for your first week.</p>'),
        ('<div class="info-card-head">🔴 S2 Class (901-998)</div>',
         '<div class="info-card-head" data-i18n="bg_class_s2">🔴 S2 Class (901-998)</div>'),
        ('<p>Hypercars. Extreme speed. Fun to drive in free roam, punishing in races until you\'re experienced.</p>',
         '<p data-i18n="bg_class_s2_desc">Hypercars. Extreme speed. Fun to drive in free roam, punishing in races until you\'re experienced.</p>'),
        # Mistake items
        ('<li><strong>Buying the most expensive car first.</strong> A 10M credit hypercar won\'t help you win early races. Build a balanced garage.</li>',
         '<li data-i18n="bg_mistake1"><strong>Buying the most expensive car first.</strong> A 10M credit hypercar won\'t help you win early races. Build a balanced garage.</li>'),
        ('<li><strong>Leaving all assists on.</strong> Turn off traction control and stability control gradually. You\'ll learn faster and earn more credits (assists reduce your difficulty bonus).</li>',
         '<li data-i18n="bg_mistake2"><strong>Leaving all assists on.</strong> Turn off traction control and stability control gradually. You\'ll learn faster and earn more credits (assists reduce your difficulty bonus).</li>'),
        ('<li><strong>Using rewind too much.</strong> Rewind is useful for learning but relying on it prevents improvement. Try limiting to 3 rewinds per race.</li>',
         '<li data-i18n="bg_mistake3"><strong>Using rewind too much.</strong> Rewind is useful for learning but relying on it prevents improvement. Try limiting to 3 rewinds per race.</li>'),
        ('<li><strong>Ignoring the festival playlist.</strong> Seasonal events give exclusive cars and big credit bonuses. Check it weekly.</li>',
         '<li data-i18n="bg_mistake4"><strong>Ignoring the festival playlist.</strong> Seasonal events give exclusive cars and big credit bonuses. Check it weekly.</li>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

# ── Cars page ──
def process_cars(html):
    # Table headers
    html = html.replace(
        '<tr><th>Model</th><th>Year</th><th>Class</th><th>Drivetrain</th></tr>',
        '<tr><th data-i18n="cars_table_th_model">Model</th><th data-i18n="cars_table_th_year">Year</th><th data-i18n="cars_table_th_class">Class</th><th data-i18n="cars_table_th_drivetrain">Drivetrain</th></tr>'
    )
    # Car types section
    mappings = [
        ('<tr><th data-i18n="cars_table_th_year">Year</th><th>Type</th><th>Example Cars</th><th>Best For</th></tr>',
         '<tr><th data-i18n="cars_types_th_type">Type</th><th data-i18n="cars_types_th_example">Example Cars</th><th data-i18n="cars_types_th_best">Best For</th></tr>'),
        # Class table headers
        ('<tr><th>Class</th><th>PI Range</th><th>Examples</th></tr>',
         '<tr><th data-i18n="cars_classes_th_class">Class</th><th data-i18n="cars_classes_th_pi">PI Range</th><th data-i18n="cars_classes_th_examples">Examples</th></tr>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

# ── Index page ──
def process_index(html):
    mappings = [
        # Route cards - button text (hero section already has data-i18n)
        ('Start Exploring</a>', 'Start Exploring</a>'),
    ]
    return html

# ── Requirements page ──
def process_requirements(html):
    mappings = [
        # Spec headers
        ('<div class="info-card-head">🟢 Minimum Spec</div>',
         '<div class="info-card-head" data-i18n="req_min_spec">Minimum — 1080p / 30 FPS</div>'),
        ('<div class="info-card-head">🟡 Recommended Spec</div>',
         '<div class="info-card-head" data-i18n="req_rec_spec">Recommended — 1440p / 60 FPS</div>'),
        ('<div class="info-card-head">🔴 Ultra Spec</div>',
         '<div class="info-card-head" data-i18n="req_ultra_spec">Ultra — 4K / 60 FPS</div>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

# ── Tools page ──
def process_tools(html):
    mappings = [
        ('<p data-i18n="tools_calc_desc">Compare speed, acceleration, handling, and braking stats across multiple cars.</p>',
         '<p data-i18n="tools_calc_desc">Compare speed, acceleration, handling, and braking stats across multiple cars.</p>'),
    ]
    return html

# ── Contact page ──
def process_contact(html):
    mappings = [
        # Intro paragraph
        ('<p>Have a correction, suggestion, or want to contribute? We\'d love to hear from you.</p>',
         '<p data-i18n="contact_intro">Have a correction, suggestion, or want to contribute? We\'d love to hear from you.</p>'),
    ]
    for old, new in mappings:
        if old in html:
            html = html.replace(old, new, 1)
    return html

def main():
    processors = {
        'faq.html': process_faq,
        'download.html': process_download,
        'beginner-guide.html': process_beginner,
        'cars.html': process_cars,
        'index.html': process_index,
        'requirements.html': process_requirements,
        'tools.html': process_tools,
        'contact.html': process_contact,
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
