"""Batch-replace Article Schema with VideoGame + Car rich Schema on all 60 vehicle pages."""
import re, os, glob, json

VEHICLE_DIR = os.path.join(os.path.dirname(__file__), 'vehicles')
OLD_SCHEMA_PATTERN = re.compile(
    r'<script type="application/ld\+json">.*?</script>',
    re.DOTALL
)


def build_schema(data: dict) -> str:
    """Build rich VideoGame + Car Schema as JSON-LD script tag."""
    desc = data.get('description', '').replace('"', '\\"')
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": f"{data['car_name']} — FH6 Complete Guide",
                "description": desc,
                "url": f"https://fh6wiki.com/vehicles/{data['slug']}.html",
                "about": {
                    "@type": "Car",
                    "name": data['car_name'],
                    "brand": {"@type": "Brand", "name": data['brand']},
                    "productionDate": data['year'],
                    "vehicleConfiguration": data['drivetrain'],
                    "vehicleEngine": {"@type": "EngineSpecification", "name": data['engine']}
                },
                "subjectOf": {
                    "@type": "VideoGame",
                    "name": "Forza Horizon 6",
                    "url": "https://fh6wiki.com",
                    "gamePlatform": ["PC", "Xbox Series X|S", "PlayStation 5"],
                    "playMode": ["SinglePlayer", "MultiPlayer"]
                },
                "datePublished": "2025-06-15",
                "dateModified": "2025-06-15",
                "author": {"@type": "Organization", "name": "FH6 Wiki", "url": "https://fh6wiki.com"},
                "publisher": {"@type": "Organization", "name": "FH6 Wiki", "url": "https://fh6wiki.com"}
            },
            {
                "@type": "Car",
                "name": data['car_name'],
                "brand": {"@type": "Brand", "name": data['brand']},
                "productionDate": data['year'],
                "vehicleConfiguration": data['drivetrain'],
                "vehicleEngine": {"@type": "EngineSpecification", "name": data['engine']},
                "weight": {"@type": "QuantitativeValue", "value": data['weight_kg'], "unitCode": "KGM"},
                "additionalProperty": [
                    {"@type": "PropertyValue", "name": "FH6 Class", "value": data['fh6_class']},
                    {"@type": "PropertyValue", "name": "Power", "value": data['power']},
                    {"@type": "PropertyValue", "name": "Speed Rating", "value": data['speed'], "unitText": "out of 10"},
                    {"@type": "PropertyValue", "name": "Handling Rating", "value": data['handling'], "unitText": "out of 10"},
                    {"@type": "PropertyValue", "name": "Acceleration Rating", "value": data['acceleration'], "unitText": "out of 10"},
                    {"@type": "PropertyValue", "name": "Launch Rating", "value": data['launch'], "unitText": "out of 10"},
                    {"@type": "PropertyValue", "name": "Braking Rating", "value": data['braking'], "unitText": "out of 10"},
                    {"@type": "PropertyValue", "name": "Performance Index", "value": data['pi'], "unitText": "PI"}
                ]
            }
        ]
    }
    json_str = json.dumps(schema, indent=2, ensure_ascii=False)
    return f'<script type="application/ld+json">\n{json_str}\n</script>'


def extract_specs(html: str) -> dict:
    data = {}
    m = re.search(r'<h1>(.+?)</h1>', html)
    data['car_name'] = m.group(1).strip() if m else ''
    m = re.search(r'<p class="subtitle">(.+?)</p>', html)
    data['description'] = m.group(1).strip() if m else ''
    stat_vals = re.findall(r'<div class="stat-val">(.+?)</div>', html)
    if len(stat_vals) >= 6:
        data['fh6_class'] = stat_vals[0].strip()
        data['drivetrain'] = stat_vals[1].strip()
        data['power'] = stat_vals[2].strip()
        data['year'] = stat_vals[3].strip()
        data['weight_raw'] = stat_vals[4].strip()
        data['engine'] = stat_vals[5].strip()
    else:
        data['fh6_class'] = data['drivetrain'] = data['power'] = ''
        data['year'] = data['weight_raw'] = data['engine'] = ''
    w = data.get('weight_raw', '0')
    w = re.sub(r'[^\d.]', '', w.replace(',', ''))
    data['weight_kg'] = w if w else '0'
    spec_rows = re.findall(
        r'<tr><td>(Speed|Handling|Acceleration|Launch|Braking|Off-Road|PI \(Stock\))</td><td>([\d.]+)</td>',
        html
    )
    spec_map = {k: v for k, v in spec_rows}
    data['speed'] = spec_map.get('Speed', '')
    data['handling'] = spec_map.get('Handling', '')
    data['acceleration'] = spec_map.get('Acceleration', '')
    data['launch'] = spec_map.get('Launch', '')
    data['braking'] = spec_map.get('Braking', '')
    data['pi'] = spec_map.get('PI (Stock)', '')
    m = re.search(r'Car List</a>\s*>\s*([^<]+?)\s*>', html)
    data['brand'] = m.group(1).strip() if m else data['car_name'].split(' ', 1)[0]
    return data


def process_file(filepath: str) -> bool:
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()
    data = extract_specs(html)
    if not data.get('car_name'):
        print(f'  SKIP {os.path.basename(filepath)}: no car name found')
        return False
    slug = os.path.splitext(os.path.basename(filepath))[0]
    data['slug'] = slug
    new_schema = build_schema(data)
    if not OLD_SCHEMA_PATTERN.search(html):
        print(f'  SKIP {os.path.basename(filepath)}: no old schema found')
        return False
    new_html = OLD_SCHEMA_PATTERN.sub(new_schema, html, count=1)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_html)
    return True


def main():
    files = sorted(glob.glob(os.path.join(VEHICLE_DIR, '*.html')))
    ok = 0
    for fp in files:
        fname = os.path.basename(fp)
        if process_file(fp):
            ok += 1
            print(f'  OK {fname}')
        else:
            print(f'  FAIL {fname}')
    print(f'\nDone: {ok}/{len(files)} files updated.')


if __name__ == '__main__':
    main()
