#!/usr/bin/env python3
"""Fix language restore code in all 12 HTML pages to handle both legacy bare-string
and current {lang,flag,label} localStorage formats."""

import re
import glob
import os

BASE = '/Users/jin/Desktop/fh6wiki'
PAGES = glob.glob(f'{BASE}/*.html')

FIXED = 0

for filepath in sorted(PAGES):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    original = html

    # Pattern: the restore block that reads localStorage and calls JSON.parse
    # We need to make JSON.parse resilient and handle missing flag/label

    # Fix 1: wrap JSON.parse in try-catch
    old1 = 'var data = JSON.parse(saved);'
    new1 = (
        'var data;\n'
        '      try { data = JSON.parse(saved); } catch(e) { data = { lang: saved }; }\n'
        '      var lang = typeof data === "string" ? data : data.lang;'
    )
    if old1 in html and new1 not in html:
        html = html.replace(old1, new1)

    # Fix 2: make flag/label restoration fallback to dropdown
    old2 = (
        "document.getElementById('langFlag').textContent = data.flag;\n"
        "      document.getElementById('langLabel').textContent = data.label;"
    )
    new2 = (
        "if (data.flag && data.label) {\n"
        "        document.getElementById('langFlag').textContent = data.flag;\n"
        "        document.getElementById('langLabel').textContent = data.label;\n"
        "      } else {\n"
        "        var opt = document.querySelector('.lang-option[data-lang=\"' + lang + '\"]');\n"
        "        if (opt) {\n"
        "          document.getElementById('langFlag').textContent = opt.getAttribute('data-flag');\n"
        "          document.getElementById('langLabel').textContent = opt.getAttribute('data-label');\n"
        "        }\n"
        "      }"
    )
    if old2 in html and new2 not in html:
        html = html.replace(old2, new2)

    # Fix 3: change fh6SetLang(data.lang) to fh6SetLang(lang)
    old3 = 'fh6SetLang(data.lang);'
    new3 = 'fh6SetLang(lang);'
    html = html.replace(old3, new3)

    # Fix 4: change opts[i].classList.toggle(... data.lang) to lang
    old4 = "opts[i].getAttribute('data-lang') === data.lang"
    new4 = "opts[i].getAttribute('data-lang') === lang"
    html = html.replace(old4, new4)

    if html != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"✅ {os.path.basename(filepath)}")
        FIXED += 1
    else:
        print(f"⏭️ {os.path.basename(filepath)} (already fixed)")

print(f"\nFixed {FIXED} pages")
