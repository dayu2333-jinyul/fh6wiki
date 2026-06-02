#!/usr/bin/env python3
"""Fix HTML files: (1) change data-i18n→data-i18n-html for elements with children,
(2) add missing data-i18n/data-i18n-html where lang keys already exist."""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent
LANG_DIR = ROOT / "lang"

with open(LANG_DIR / "en.json", "r", encoding="utf-8") as f:
    LANG_KEYS = set(json.load(f).keys())

SKIP_CLASSES = {"lang-option", "lang-switcher", "lang-dropdown", "lang-toggle"}
HTML_FILES = sorted(ROOT.glob("*.html")) + sorted((ROOT / "vehicles").glob("*.html"))


def fix_data_i18n_children(html):
    """Change data-i18n to data-i18n-html on elements that have children."""
    pattern = r'(<([a-zA-Z0-9]+)([^>]*)\bdata-i18n="([^"]+)"([^>]*)>)(.+?)(</\2>)'

    def replacer(m):
        content = m.group(6).strip()
        if not re.search(r'<\w+[ >]', content):
            return m.group(0)
        tag_open = m.group(1)
        new_open = tag_open.replace('data-i18n="', 'data-i18n-html="', 1)
        return new_open + m.group(6) + m.group(7)

    return re.sub(pattern, replacer, html, flags=re.DOTALL)


def find_missing_i18n(html):
    """Find elements whose text matches a lang key but lack i18n attr."""
    issues = []
    with open(LANG_DIR / "en.json", "r", encoding="utf-8") as f:
        en_pack = json.load(f)
    text_to_key = {v: k for k, v in en_pack.items()}

    tag_pattern = r'<(h[1-6]|p|span|div|th|td|li|a|small|strong|label|button)\b([^>]*)>([^<]+)</\1>'
    for m in re.finditer(tag_pattern, html):
        tag = m.group(1)
        attrs = m.group(2)
        text = m.group(3).strip()
        if 'data-i18n=' in attrs or 'data-i18n-html=' in attrs:
            continue
        if any(skip in attrs for skip in SKIP_CLASSES):
            continue
        if text not in text_to_key:
            continue

        inner_match = re.search(
            rf'<{tag}\b[^>]*>(.+?)</{tag}>',
            html[m.start():m.end() + len(m.group(0))],
            re.DOTALL,
        )
        has_children = inner_match and bool(re.search(r'<\w+[ >]', inner_match.group(1)))
        attr_use = 'data-i18n-html' if has_children else 'data-i18n'
        issues.append({'tag': tag, 'text': text[:80], 'key': text_to_key[text], 'attr': attr_use})

    return issues


def collect_new_texts(html):
    """Collect translatable text without i18n, where no matching key exists."""
    new_texts = set()
    with open(LANG_DIR / "en.json", "r", encoding="utf-8") as f:
        en_pack = json.load(f)

    tag_pattern = r'<(h[1-6]|p|span|div|th|td|li|a|small|strong|label|button)\b([^>]*)>([^<]+)</\1>'
    for m in re.finditer(tag_pattern, html):
        tag = m.group(1)
        attrs = m.group(2)
        text = m.group(3).strip()
        if 'data-i18n=' in attrs or 'data-i18n-html=' in attrs or 'data-i18n-placeholder=' in attrs:
            continue
        if any(skip in attrs for skip in SKIP_CLASSES):
            continue
        if re.match(r'^[\d.,%°↑↓×–—/·~$&;:\s]+$', text):
            continue
        if len(text) < 3:
            continue

        if text not in en_pack.values():
            new_texts.add(text)

    return new_texts


def main():
    # Step 1: Fix data-i18n → data-i18n-html for elements with children
    print("=== Step 1: Fix data-i18n with children ===")
    for fp in HTML_FILES:
        with open(fp, "r", encoding="utf-8") as f:
            html = f.read()
        fixed = fix_data_i18n_children(html)
        if fixed != html:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(fixed)
            print(f"  Fixed: {fp.name}")

    # Step 2: Find missing i18n where keys already exist
    print("\n=== Step 2: Missing i18n attrs (keys exist) ===")
    for fp in HTML_FILES:
        with open(fp, "r", encoding="utf-8") as f:
            html = f.read()
        issues = find_missing_i18n(html)
        if issues:
            print(f"\n  {fp.name}:")
            for iss in issues[:10]:
                print(f"    {iss['attr']}=\"{iss['key']}\" on <{iss['tag']}>: \"{iss['text']}\"")
            if len(issues) > 10:
                print(f"    ... and {len(issues) - 10} more")

    # Step 3: Collect all new texts that need keys
    print("\n=== Step 3: New texts needing keys ===")
    all_new = set()
    for fp in HTML_FILES:
        with open(fp, "r", encoding="utf-8") as f:
            html = f.read()
        all_new.update(collect_new_texts(html))

    print(f"  Total unique new texts: {len(all_new)}")
    for t in sorted(all_new)[:50]:
        print(f"    {t[:100]}")
    if len(all_new) > 50:
        print(f"  ... and {len(all_new) - 50} more")


if __name__ == "__main__":
    main()
