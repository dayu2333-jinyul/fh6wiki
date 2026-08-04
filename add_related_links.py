#!/usr/bin/env python3
"""Add Related Guides section to all content pages that don't have one.
Matches guides by keyword relevance to each page's topic."""

import os
import re
import sys
from pathlib import Path

BASE = Path("/Users/jin/Desktop/sites/内容站/fh6wiki")
EXCLUDE = {"index.html", "404.html", "privacy-policy.html", "terms-of-service.html",
           "about.html", "contact.html", "faq.html", "ads.txt", "_headers", "_redirects"}

def extract_title(filepath):
    """Extract <title> text and <meta name=description> from HTML."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return "", "", ""

    title_match = re.search(r'<title>(.*?)</title>', content, re.DOTALL)
    desc_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', content, re.IGNORECASE)
    h1_match = re.search(r'<h1[^>]*>(.*?)</h1>', content, re.DOTALL)

    title = title_match.group(1).strip() if title_match else ""
    desc = desc_match.group(1).strip() if desc_match else ""
    h1 = h1_match.group(1).strip() if h1_match else ""
    return title, desc, h1

def tokenize(text):
    """Extract meaningful keywords from text."""
    stopwords = {'the','a','an','is','are','was','were','be','been','being',
                 'have','has','had','do','does','did','will','would','shall','should',
                 'may','might','must','can','could','i','me','my','we','our','you','your',
                 'he','she','it','its','they','them','their','this','that','these','those',
                 'in','on','at','to','for','of','with','by','from','as','into','through',
                 'and','or','not','no','nor','but','if','so','yet','all','both','each',
                 'every','few','more','most','other','some','such','only','own','same',
                 'than','too','very','just','also','now','how','what','when','where','which',
                 'who','whom','why','here','there','then','get','got','use','new','best',
                 'complete','every','guide','fh6','fh','forza','horizon'}

    words = re.findall(r'[a-zA-Z0-9]+', text.lower())
    return set(w for w in words if w not in stopwords and len(w) > 1)

def build_catalog():
    """Build a catalog of all guide/article pages with their keywords."""
    catalog = []
    for root, dirs, files in os.walk(BASE):
        for f in files:
            if not f.endswith('.html'):
                continue
            if f in EXCLUDE:
                continue

            fullpath = os.path.join(root, f)
            relpath = os.path.relpath(fullpath, BASE)

            # Skip index pages
            if os.path.basename(relpath) in EXCLUDE:
                continue

            title, desc, h1 = extract_title(fullpath)
            text_for_keywords = f"{title} {desc} {h1}"
            keywords = tokenize(text_for_keywords)

            # Derive URL
            url = '/' + relpath.replace('\\', '/')
            # Get display title (prefer h1, then title, strip site name)
            display = h1 or title
            display = re.sub(r'\s*[-–|]\s*FH6\s*Wiki.*$', '', display)
            display = re.sub(r'\s*[-–|]\s*Forza\s*Horizon.*$', '', display, flags=re.IGNORECASE)

            catalog.append({
                'url': url,
                'title': display,
                'keywords': keywords
            })
    return catalog

def score_relevance(page_keywords, guide):
    """Score how relevant a guide is to this page. Higher = more relevant."""
    overlap = len(page_keywords & guide['keywords'])
    return overlap

def pick_related(page_keywords, catalog, current_url, n=6):
    """Pick n most relevant guides, excluding self."""
    scored = []
    for g in catalog:
        if g['url'] == current_url:
            continue
        s = score_relevance(page_keywords, g)
        scored.append((s, g))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [g for s, g in scored[:n]]

def build_related_html(guides):
    """Build the Related Guides HTML."""
    items = '\n'.join(f'<li><a href="{g["url"]}">{g["title"]}</a></li>' for g in guides)
    # Use same format as existing pages
    return f'''<section class="related-articles" style="margin-top:48px;padding-top:32px;border-top:1px solid #252540;">
<h2 style="font-size:20px;">Related Guides</h2>
<ul style="list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:8px;">
{items}
</ul>
</section>'''

def process_file(filepath, catalog, dry_run=False):
    """Add related-articles section to a single file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    if 'related-articles' in content:
        return False  # Already has it

    # Get page keywords
    title, desc, h1 = extract_title(filepath)
    page_keywords = tokenize(f"{title} {desc} {h1}")

    # Get relative URL for self-exclusion
    relpath = '/' + os.path.relpath(filepath, BASE).replace('\\', '/')

    # Pick related guides
    related = pick_related(page_keywords, catalog, relpath)
    if len(related) < 3:
        # Fallback: add some popular guides
        popular = [g for g in catalog if g['url'] not in {relpath} and g['url'] not in {r['url'] for r in related}]
        related += popular[:6-len(related)]

    related_html = build_related_html(related)

    if dry_run:
        print(f"  {relpath}")
        for g in related:
            print(f"    -> {g['url']}: {g['title'][:80]}")
        return True

    # Insert before </footer> or <footer
    # Try to find the footer closing tag
    if '</footer>' in content:
        content = content.replace('</footer>', related_html + '\n\n</footer>', 1)
    elif '<footer' in content:
        # Insert before the footer opening
        idx = content.rfind('<footer')
        content = content[:idx] + related_html + '\n\n' + content[idx:]
    else:
        # Insert before </body>
        content = content.replace('</body>', related_html + '\n\n</body>', 1)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return True

def main():
    dry_run = '--dry-run' in sys.argv

    print("Building guide catalog...")
    catalog = build_catalog()
    print(f"Catalog: {len(catalog)} pages")

    print(f"\n{'[DRY RUN] ' if dry_run else ''}Processing pages missing related-articles...")

    updated = 0
    for root, dirs, files in os.walk(BASE):
        for f in sorted(files):
            if not f.endswith('.html'):
                continue
            if f in EXCLUDE:
                continue

            fullpath = os.path.join(root, f)
            if process_file(fullpath, catalog, dry_run):
                updated += 1

    if dry_run:
        print(f"\nWould update {updated} pages")
    else:
        print(f"\nUpdated {updated} pages")

if __name__ == '__main__':
    main()
