#!/usr/bin/env python3
"""Scan all HTML files for i18n gaps: (1) data-i18n on elements with children, (2) untranslated text."""
import re
from pathlib import Path

ROOT = Path(__file__).parent
HTML_FILES = sorted(ROOT.glob("*.html")) + sorted((ROOT / "vehicles").glob("*.html"))

SKIP_TAGS = {"script", "style", "svg", "noscript", "meta", "link"}
SKIP_CLASSES = {"lang-option", "lang-switcher", "lang-dropdown", "lang-toggle"}
I18N_ATTRS = ["data-i18n", "data-i18n-html", "data-i18n-placeholder", "data-i18n-title", "data-i18n-aria"]


def has_i18n_attr(elem_html):
    for attr in I18N_ATTRS:
        if attr in elem_html:
            return True
    return False


def scan_html(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        html = f.read()

    issues = []

    # 1. data-i18n WITH children → should be data-i18n-html
    pattern = r'<([a-zA-Z0-9]+)([^>]*\bdata-i18n="([^"]+)"[^>]*)>(.+?)</\1>'
    for m in re.finditer(pattern, html, re.DOTALL):
        tag = m.group(1)
        content = m.group(4).strip()
        i18n_key = m.group(3)
        has_children = bool(re.search(r'<\w+[ >]', content))
        if has_children:
            issues.append(f"  data-i18n WITH children → change to data-i18n-html: key='{i18n_key}' tag=<{tag}>")

    # 2. Text-bearing elements WITHOUT any i18n attr
    text_tags = r'<(h[1-6]|p|span|div|th|td|li|a|small|strong|label|button|figcaption|caption|summary)\b([^>]*)>([^<]+)</\1>'
    for m in re.finditer(text_tags, html, re.DOTALL):
        tag_open = m.group(0)
        tag = m.group(1)
        attrs = m.group(2)
        text = m.group(3).strip()

        if not text:
            continue
        if has_i18n_attr(tag_open):
            continue
        if any(skip in tag_open for skip in SKIP_CLASSES):
            continue
        if re.match(r'^[\d.,%°↑↓×–—/·\s]+$', text):
            continue
        if len(text) < 3:
            continue

        issues.append(f"  NO i18n: {text[:100]}")

    return issues


def main():
    for fp in HTML_FILES:
        issues = scan_html(fp)
        if issues:
            print(f"\n{fp.name} ({len(issues)} issues):")
            seen = set()
            uniq = []
            for iss in issues:
                if iss not in seen:
                    seen.add(iss)
                    uniq.append(iss)
            for iss in uniq[:30]:
                print(iss)
            if len(uniq) > 30:
                print(f"  ... and {len(uniq) - 30} more")


if __name__ == "__main__":
    main()
