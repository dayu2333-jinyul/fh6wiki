"""Extract all 60 car specs into a single JSON file for the comparison tool."""
import re, os, glob, json

VEHICLE_DIR = os.path.join(os.path.dirname(__file__), 'vehicles')

def extract_specs(html, slug):
    data = {"slug": slug}
    m = re.search(r'<h1>(.+?)</h1>', html)
    data['name'] = m.group(1).strip() if m else slug
    m = re.search(r'<p class="subtitle">(.+?)</p>', html)
    data['description'] = m.group(1).strip() if m else ''
    stat_vals = re.findall(r'<div class="stat-val">(.+?)</div>', html)
    if len(stat_vals) >= 6:
        data['class'] = stat_vals[0].strip()
        data['drivetrain'] = stat_vals[1].strip()
        data['power'] = stat_vals[2].strip()
        data['year'] = stat_vals[3].strip()
        data['weight'] = stat_vals[4].strip()
        data['engine'] = stat_vals[5].strip()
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
    data['offroad'] = spec_map.get('Off-Road', '')
    data['pi'] = spec_map.get('PI (Stock)', '')
    m = re.search(r'Car List</a>\s*>\s*([^<]+?)\s*>', html)
    data['brand'] = m.group(1).strip() if m else data['name'].split(' ', 1)[0]
    og = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    data['image'] = og.group(1) if og else ''
    return data

def main():
    cars = []
    for fp in sorted(glob.glob(os.path.join(VEHICLE_DIR, '*.html'))):
        slug = os.path.splitext(os.path.basename(fp))[0]
        with open(fp, 'r', encoding='utf-8') as f:
            html = f.read()
        car = extract_specs(html, slug)
        cars.append(car)
    out_path = os.path.join(os.path.dirname(__file__), 'js', 'car-data.json')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(cars, f, indent=2, ensure_ascii=False)
    print(f'Extracted {len(cars)} cars -> {out_path}')

if __name__ == '__main__':
    main()
