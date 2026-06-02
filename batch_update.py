#!/usr/bin/env python3
"""Batch updates for fh6wiki HTML pages — common pattern replacements."""
import re, os, glob

BASE = os.path.expanduser('~/Desktop/sites/内容站/fh6wiki')
html_files = glob.glob(os.path.join(BASE, '*.html'))

STANDARD_NAV = '''<nav>
  <a href="/" class="logo">FH6<span>Wiki</span></a>
  <button class="nav-toggle" id="navToggle" aria-label="Toggle menu" aria-expanded="false">
    <span></span><span></span><span></span>
  </button>
  <div class="nav-menu" id="navMenu">
    <a href="/" data-nav="home" data-i18n="nav_home">Home</a>
    <a href="cars.html" data-nav="cars" data-i18n="nav_car_list">Car List</a>
    <a href="map.html" data-nav="map" data-i18n="nav_map">Map</a>
    <a href="beginner-guide.html" data-nav="beginner" data-i18n="nav_beginner_guide">Beginner Guide</a>
    <a href="guides.html" data-nav="guides" data-i18n="nav_guides">Guides</a>
    <a href="compare-cars.html" data-nav="compare">Compare Cars</a>
    <a href="download.html" data-nav="download" data-i18n="nav_download">Download</a>
    <a href="requirements.html" data-nav="requirements" data-i18n="nav_requirements">Requirements</a>
    <a href="tools.html" data-nav="tools" data-i18n="nav_tools">Tools</a>
    <a href="faq.html" data-nav="faq" data-i18n="nav_faq">FAQ</a>
    <div class="lang-switcher">
      <button class="lang-toggle" onclick="var d=document.getElementById('langDropdown');d.classList.toggle('open');event.stopPropagation();" aria-label="Switch language">
        <span id="langFlag">🇺🇸</span> <span id="langLabel">English</span> <span class="arrow">▾</span>
      </button>
      <div class="lang-dropdown" id="langDropdown">
        <span class="lang-option active" data-lang="en" data-flag="🇺🇸" data-label="English" onclick="fh6SwitchLang(this)">🇺🇸 English</span>
        <span class="lang-option" data-lang="zh" data-flag="🇨🇳" data-label="简体中文" onclick="fh6SwitchLang(this)">🇨🇳 简体中文</span>
        <span class="lang-option" data-lang="ja" data-flag="🇯🇵" data-label="日本語" onclick="fh6SwitchLang(this)">🇯🇵 日本語</span>
        <span class="lang-option" data-lang="ko" data-flag="🇰🇷" data-label="한국어" onclick="fh6SwitchLang(this)">🇰🇷 한국어</span>
        <span class="lang-option" data-lang="de" data-flag="🇩🇪" data-label="Deutsch" onclick="fh6SwitchLang(this)">🇩🇪 Deutsch</span>
        <span class="lang-option" data-lang="es" data-flag="🇪🇸" data-label="Español" onclick="fh6SwitchLang(this)">🇪🇸 Español</span>
        <span class="lang-option" data-lang="fr" data-flag="🇫🇷" data-label="Français" onclick="fh6SwitchLang(this)">🇫🇷 Français</span>
        <span class="lang-option" data-lang="pt" data-flag="🇧🇷" data-label="Português" onclick="fh6SwitchLang(this)">🇧🇷 Português</span>
      </div>
    </div>
  </div>
</nav>'''

PAGE_NAV_MAP = {
    'index.html': 'home',
    'cars.html': 'cars',
    'map.html': 'map',
    'beginner-guide.html': 'beginner',
    'guides.html': 'guides',
    'compare-cars.html': 'compare',
    'download.html': 'download',
    'requirements.html': 'requirements',
    'tools.html': 'tools',
    'faq.html': 'faq',
    'contact.html': 'contact',
    'compare.html': 'compare',
    'privacy-policy.html': 'privacy',
}

SKIP_LINK = '<a class="skip-link" href="#content">Skip to content</a>'
BACK_TO_TOP = '<button class="back-to-top" id="backToTop" aria-label="Back to top">↑</button>'
UI_SCRIPT = '<script defer src="js/ui.js"></script>'

for fpath in html_files:
    fname = os.path.basename(fpath)
    print(f'Processing {fname}...')

    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # 1. Replace onclick="setLang(this)" with onclick="fh6SwitchLang(this)"
    content = content.replace('onclick="setLang(this)"', 'onclick="fh6SwitchLang(this)"')

    # 2. Remove inline setLang function blocks
    content = re.sub(
        r'<script>\s*function setLang\(el\)\s*\{.*?</script>\s*',
        '',
        content,
        flags=re.DOTALL
    )

    # 3. Remove IIFE restore+click-outside scripts
    content = re.sub(
        r"<script>\s*\(function\(\)\s*\{.*?localStorage\.getItem\('fh6wiki-lang'\).*?</script>\s*",
        '',
        content,
        flags=re.DOTALL
    )

    content = re.sub(
        r"<script>\s*document\.addEventListener\('click',\s*function\(e\)\s*\{.*?lang-switcher.*?</script>\s*",
        '',
        content,
        flags=re.DOTALL
    )

    # 4. Add data-page attribute to <html> tag
    page_id = PAGE_NAV_MAP.get(fname, '')
    if page_id and 'data-page=' not in content:
        content = content.replace(
            '<html lang="en">',
            f'<html lang="en" data-page="{page_id}">'
        )

    # 5. Add skip-link after <body>
    if 'skip-link' not in content:
        content = re.sub(
            r'<body>\s*\n',
            f'<body>\n{SKIP_LINK}\n\n',
            content,
            count=1
        )

    # 6. Replace nav block with standard nav
    content = re.sub(
        r'<nav>.*?</nav>',
        STANDARD_NAV,
        content,
        flags=re.DOTALL
    )

    # 7. Add back-to-top + ui.js before </body>
    if 'backToTop' not in content:
        content = content.replace(
            '</body>',
            f'\n{BACK_TO_TOP}\n{UI_SCRIPT}\n</body>'
        )

    if content != original:
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'  ✓ Updated {fname}')
    else:
        print(f'  - No changes for {fname}')

print('Done.')
