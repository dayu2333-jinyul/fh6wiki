#!/usr/bin/env python3
"""Batch-modify all fh6wiki HTML pages to integrate i18n.js."""
import os, re, glob

BASE = '/Users/jin/Desktop/fh6wiki'

def process_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()

    modified = False

    # 1. Add i18n.js script before </body> (before the inline script block)
    if 'js/i18n.js' not in html:
        html = html.replace(
            '\n<script>\nfunction setLang',
            '\n<script src="js/i18n.js"></script>\n<script>\nfunction setLang'
        )
        modified = True

    # 2. In setLang(), add fh6SetLang(lang); after saving to localStorage
    # Pattern: after localStorage.setItem(...) and catch, before // Close
    if 'fh6SetLang(lang);' not in html:
        html = re.sub(
            r'(localStorage\.setItem\(\'fh6wiki-lang\', JSON\.stringify\(\{lang:lang, flag:flag, label:label\}\)\);\s*\} catch\(e\) \{\}\s*)',
            r'\1  fh6SetLang(lang);\n  ',
            html
        )
        modified = True

    # 3. In restore IIFE, add fh6SetLang(data.lang); after restoring active state
    if "fh6SetLang(data.lang);" not in html:
        html = re.sub(
            r'(opts\[i\]\.classList\.toggle\(\'active\', opts\[i\]\.getAttribute\(\'data-lang\'\) === data\.lang\);)',
            r"\1\n          fh6SetLang(data.lang);",
            html
        )
        # Also handle the case where setLang was already called during restore
        html = re.sub(
            r'(document\.getElementById\(\'langLabel\'\)\.textContent = data\.label;)\s*\n\s*(var opts)',
            r'\1\n        fh6SetLang(data.lang);\n        \2',
            html
        )
        modified = True

    if modified:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False

def main():
    html_files = glob.glob(os.path.join(BASE, '*.html'))
    for f in sorted(html_files):
        name = os.path.basename(f)
        changed = process_file(f)
        print(f"  {name}: {'MODIFIED' if changed else 'skipped'}")

if __name__ == '__main__':
    main()
