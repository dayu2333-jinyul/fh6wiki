#!/usr/bin/env python3
"""
Add data-i18n attributes to all untagged translatable table cells.
Uses the key mapping from /tmp/new_keys.json to find and tag cells.
"""

import json
import re
import os

BASE = '/Users/jin/Desktop/fh6wiki'

# Load key → English text mapping
with open('/tmp/new_keys.json', 'r', encoding='utf-8') as f:
    KEY_MAP = json.load(f)

# Pages that need fixing
PAGES = [
    'cars.html',
    'beginner-guide.html',
    'compare.html',
    'guides.html',
    'download.html',
    'requirements.html',
]

def tag_cell(html, text, key):
    """Find an untagged <td>text</td> or <th>text</th> and add data-i18n attribute.
    Returns (new_html, success_bool)"""
    # Escape special regex chars in text
    escaped = re.escape(text)

    # Pattern: <td>text</td> or <th>text</th> without any attributes
    pattern = rf'<(td|th)>{escaped}</\1>'

    match = re.search(pattern, html)
    if match:
        tag = match.group(1)
        replacement = f'<{tag} data-i18n="{key}">{text}</{tag}>'
        new_html = html[:match.start()] + replacement + html[match.end():]
        return new_html, True

    # Try with whitespace variations
    pattern2 = rf'<(td|th)>\s*{escaped}\s*</\1>'
    match = re.search(pattern2, html)
    if match:
        tag = match.group(1)
        # Preserve original whitespace
        original = match.group(0)
        inner = re.sub(rf'</?{tag}>', '', original)
        inner_stripped = inner.strip()
        replacement = f'<{tag} data-i18n="{key}">{inner_stripped}</{tag}>'
        new_html = html[:match.start()] + replacement + html[match.end():]
        return new_html, True

    return html, False


def tag_cell_with_attrs(html, text, key, existing_attr_pattern=None):
    """Find a cell that already has some attributes (like class) and add data-i18n."""
    escaped = re.escape(text)

    # Pattern for <td class="..." ...>text</td>
    pattern = rf'<(td|th)([^>]*?)>{escaped}\s*</\1>'

    match = re.search(pattern, html)
    if match:
        tag = match.group(1)
        existing_attrs = match.group(2)
        # Check if data-i18n already present
        if 'data-i18n' in existing_attrs:
            return html, False
        replacement = f'<{tag}{existing_attrs} data-i18n="{key}">{text}</{tag}>'
        new_html = html[:match.start()] + replacement + html[match.end():]
        return new_html, True

    return html, False


def main():
    total_tagged = 0
    total_failed = 0

    for page in PAGES:
        filepath = os.path.join(BASE, page)
        with open(filepath, 'r', encoding='utf-8') as f:
            html = f.read()

        original = html
        page_tagged = 0
        page_failed = 0

        # Get keys relevant to this page
        # Map key prefixes to pages
        prefix_map = {
            'cars_': 'cars.html',
            'bg_credits_': 'beginner-guide.html',
            'compare_': 'compare.html',
            'guides_': 'guides.html',
            'dl_': 'download.html',
            'req_features_': 'requirements.html',
        }

        page_keys = {}
        for key, text in KEY_MAP.items():
            matched = False
            for prefix, p in prefix_map.items():
                if key.startswith(prefix) and p == page:
                    matched = True
                    break
            if matched:
                page_keys[key] = text

        if not page_keys:
            continue

        print(f"\n📄 {page}: {len(page_keys)} keys to tag")

        # Try simple pattern first, then pattern with attrs
        for key, text in page_keys.items():
            new_html, ok = tag_cell(html, text, key)
            if ok:
                html = new_html
                page_tagged += 1
                continue

            new_html, ok = tag_cell_with_attrs(html, text, key)
            if ok:
                html = new_html
                page_tagged += 1
                continue

            # Try with <strong> or other inline tags inside
            # Pattern: <td>prefix <strong>text</strong> suffix</td>
            # For now, just report failure
            print(f"  ❌ Could not tag: {key} = \"{text[:80]}\"")
            page_failed += 1

        if html != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"  ✅ Tagged: {page_tagged}, Failed: {page_failed}")

        total_tagged += page_tagged
        total_failed += page_failed

    print(f"\n{'='*50}")
    print(f"Total tagged: {total_tagged}, Total failed: {total_failed}")

if __name__ == '__main__':
    main()
