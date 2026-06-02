"""Generate static HTML location tables for map.html (SEO + accessibility)."""
import re, os

MAP_PATH = os.path.join(os.path.dirname(__file__), 'map.html')

def extract_markers(html):
    match = re.search(r'var MARKERS = (\[.*?\]);', html, re.DOTALL)
    if not match:
        return []
    raw = match.group(1)
    markers = []
    for m in re.finditer(r"\{name:\"([^\"]+)\",type:\"([^\"]+)\",lat:([\d.]+),lng:([\d.-]+),target:\"([^\"]*)\",guide:\"([^\"]+)\"\}", raw):
        markers.append({
            'name': m.group(1),
            'type': m.group(2),
            'lat': m.group(3),
            'lng': m.group(4),
            'target': m.group(5),
            'guide': m.group(6)
        })
    return markers

def build_static_section(markers):
    TYPE_ORDER = [
        ('danger', 'Danger Signs', 'Jump Distance'),
        ('trap', 'Speed Traps', 'Point Speed'),
        ('zone', 'Speed Zones', 'Average Speed'),
        ('drift', 'Drift Zones', 'Drift Score'),
        ('barn', 'Barn Finds', 'Reward Car'),
        ('xp', 'XP Boards', 'XP Reward'),
    ]
    parts = ['<div class="map-static-directory" style="margin-top:32px;">']
    parts.append('<h2>Complete Location Directory</h2>')
    parts.append('<p>All 53 map locations organized by category. Use Ctrl+F to search. '
                  'This directory ensures all location data is accessible to search engines and screen readers.</p>')

    for type_key, heading, target_label in TYPE_ORDER:
        group = [m for m in markers if m['type'] == type_key]
        if not group:
            continue
        parts.append(f'<h3 id="static-{type_key}">{heading} ({len(group)})</h3>')
        parts.append('<table>')
        parts.append('<tr><th>#</th><th>Name</th><th>Coordinates</th>')
        if target_label:
            parts.append(f'<th>{target_label}</th>')
        parts.append('<th>Guide</th></tr>')
        for i, m in enumerate(group, 1):
            coords = f'{m["lat"]}, {m["lng"]}'
            target = m['target']
            parts.append('<tr>')
            parts.append(f'<td>{i}</td>')
            parts.append(f'<td>{m["name"]}</td>')
            parts.append(f'<td>{coords}</td>')
            if target_label:
                parts.append(f'<td>{target}</td>')
            parts.append(f'<td><a href="{m["guide"]}">Full Guide</a></td>')
            parts.append('</tr>')
        parts.append('</table>')

    parts.append('</div>')
    return '\n'.join(parts)

def main():
    with open(MAP_PATH, 'r', encoding='utf-8') as f:
        html = f.read()

    if 'map-static-directory' in html:
        print('Removing existing static section...')
        html = re.sub(r'<div class="map-static-directory".*?</div>\n\n', '', html, flags=re.DOTALL)

    markers = extract_markers(html)
    print(f'Extracted {len(markers)} markers from MARKERS array')

    static_html = build_static_section(markers)

    insert_before = '<footer class="site-footer">'
    if insert_before in html:
        html = html.replace(insert_before, static_html + '\n\n' + insert_before)
    else:
        print('ERROR: Could not find insertion point')
        return

    with open(MAP_PATH, 'w', encoding='utf-8') as f:
        f.write(html)

    print('Done. Static location directory added to map.html')

if __name__ == '__main__':
    main()
