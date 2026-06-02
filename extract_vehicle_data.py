#!/usr/bin/env python3
"""Extract dynamic content from vehicle HTML files into structured JSON for i18n."""
import json
import re
from pathlib import Path

VEHICLES_DIR = Path(__file__).parent / "vehicles"
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def extract_with_regex(html: str) -> dict:
    """Use regex to extract all vehicle content reliably."""
    data = {}

    # --- Hero section ---
    m = re.search(r"<h1>(.+?)</h1>", html)
    if m:
        data["name"] = m.group(1).strip()

    m = re.search(r'<p class="subtitle">(.+?)</p>', html)
    if m:
        data["description"] = m.group(1).strip()

    # Stat values (in order: class, drivetrain, power, year, weight, engine)
    stat_vals = re.findall(r'<div class="stat-val">(.+?)</div>', html)
    data["stat_vals"] = [v.strip() for v in stat_vals]

    # Image
    m = re.search(r'<img src="\.\./images/vehicles/([^"]+)"', html)
    if m:
        data["image"] = m.group(1).strip()

    # --- Spec rows ---
    spec_block = re.search(r"<h2[^>]*>Vehicle Specs</h2>.*?<table>(.*?)</table>", html, re.DOTALL)
    specs = []
    if spec_block:
        rows = re.findall(r"<tr>\s*<td>(.+?)</td>\s*<td>(.+?)</td>\s*<td>(.+?)</td>\s*</tr>", spec_block.group(1), re.DOTALL)
        for r in rows:
            specs.append({"spec": r[0].strip(), "value": r[1].strip(), "notes": r[2].strip()})
    data["specs"] = specs

    # --- Pros ---
    pros_block = re.search(r'<div class="pro-con pros">(.*?)</div>', html, re.DOTALL)
    pros = []
    if pros_block:
        pros = [li.strip() for li in re.findall(r"<li>(.+?)</li>", pros_block.group(1), re.DOTALL)]
    data["pros"] = pros

    # --- Cons ---
    cons_block = re.search(r'<div class="pro-con cons">(.*?)</div>', html, re.DOTALL)
    cons = []
    if cons_block:
        cons = [li.strip() for li in re.findall(r"<li>(.+?)</li>", cons_block.group(1), re.DOTALL)]
    data["cons"] = cons

    # --- Tuning cards ---
    tuning_block = re.search(r"<h2[^>]*>Best Tuning Setup</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    tuning_cards = []
    if tuning_block:
        cards = re.findall(r'<div class="tuning-card">(.*?)</div>\s*(?:</div>|<h2)', tuning_block.group(1), re.DOTALL)
        for card_html in cards:
            h3_m = re.search(r"<h3>(.+?)</h3>", card_html)
            rows = []
            for kv in re.findall(r'<div class="kv-row"><span>(.+?)</span>(.+?)</div>', card_html):
                rows.append({"key": kv[0].strip(), "value": kv[1].strip()})
            if h3_m:
                tuning_cards.append({"title": h3_m.group(1).strip(), "rows": rows})
    data["tuning"] = tuning_cards

    # --- Acquisition cards ---
    acq_block = re.search(r"<h2[^>]*>How to Get It</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    acq_cards = []
    if acq_block:
        cards = re.findall(r'<div class="info-card">(.*?)</div>\s*(?:</div>|<h2)', acq_block.group(1), re.DOTALL)
        for card_html in cards:
            head_m = re.search(r'<div class="info-card-head">(.+?)</div>', card_html)
            body_m = re.search(r"<p>(.+?)</p>", card_html, re.DOTALL)
            if head_m and body_m:
                acq_cards.append({"title": head_m.group(1).strip(), "body": body_m.group(1).strip()})
    data["acquisition"] = acq_cards

    # --- Events ---
    event_block = re.search(r"<h2[^>]*>Best Events For This Car</h2>.*?<table>(.*?)</table>", html, re.DOTALL)
    events = []
    if event_block:
        rows = re.findall(r"<tr>\s*<td>(.+?)</td>\s*<td[^>]*>(.+?)</td>\s*<td>(.+?)</td>\s*</tr>", event_block.group(1), re.DOTALL)
        for r in rows:
            events.append({"type": r[0].strip(), "rating": r[1].strip(), "notes": r[2].strip()})
    data["events"] = events

    # --- Related Guides ---
    guides_block = re.search(r"<h2[^>]*>Related Guides</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    guides = []
    if guides_block:
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>\s*<h4>(.+?)</h4>\s*<p>(.+?)</p>\s*</a>', guides_block.group(1), re.DOTALL):
            guides.append({"title": m.group(2).strip(), "description": m.group(3).strip(), "url": m.group(1).strip()})
    data["relatedGuides"] = guides

    # --- Map Locations ---
    map_block = re.search(r"<h2[^>]*>Map Locations Where This Car Excels</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    map_locs = []
    if map_block:
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>\s*<h4>(.+?)</h4>\s*<p>(.+?)</p>\s*</a>', map_block.group(1), re.DOTALL):
            map_locs.append({"title": m.group(2).strip(), "description": m.group(3).strip(), "url": m.group(1).strip()})
    data["mapLocations"] = map_locs

    # --- History ---
    hist_m = re.search(r"<h2[^>]*>Real Car History[^<]*</h2>\s*<p>(.+?)</p>", html, re.DOTALL)
    data["history"] = [hist_m.group(1).strip()] if hist_m else []

    # --- Driving Impressions ---
    driving_block = re.search(r"<h2[^>]*>In-Depth Driving Impressions</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    driving_paras = []
    if driving_block:
        driving_paras = [p.strip() for p in re.findall(r"<p>(.+?)</p>", driving_block.group(1), re.DOTALL)]
    data["drivingImpressions"] = driving_paras

    # --- Upgrade Guide ---
    upgrade_block = re.search(r"<h2[^>]*>Upgrade Path[^<]*</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    upgrade_paras = []
    if upgrade_block:
        upgrade_paras = [p.strip() for p in re.findall(r"<p>(.+?)</p>", upgrade_block.group(1), re.DOTALL)]
    data["upgradeGuide"] = upgrade_paras

    # --- Driving Tips ---
    tips_block = re.search(r"<h2[^>]*>Pro Driving Tips[^<]*</h2>(.*?)(?:<h2[^>]*>|$)", html, re.DOTALL)
    tips_paras = []
    if tips_block:
        tips_paras = [p.strip() for p in re.findall(r"<p>(.+?)</p>", tips_block.group(1), re.DOTALL)]
    data["drivingTips"] = tips_paras

    # --- Similar Cars ---
    similar_block = re.search(r"<h2[^>]*>Similar Cars</h2>(.*?)(?:</div>\s*<footer|$)", html, re.DOTALL)
    similar = []
    if similar_block:
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>\s*<h4>(.+?)</h4>\s*<p>(.+?)</p>\s*</a>', similar_block.group(1), re.DOTALL):
            slug = m.group(1).strip().replace(".html", "")
            similar.append({"name": m.group(2).strip(), "slug": slug, "meta": m.group(3).strip()})
    data["similarCars"] = similar

    # --- Brand from breadcrumb ---
    m = re.search(r'&rsaquo;\s*(\S[^&]+?)\s*&rsaquo;\s*' + re.escape(data.get("name", "")), html)
    if m:
        data["brand"] = m.group(1).strip()

    return data


def wrap(text: str) -> dict:
    return {"en": text}


def wrap_list(items: list) -> list:
    return [wrap(item) for item in items]


def build_vehicle_json(html_path: Path) -> dict:
    html = html_path.read_text(encoding="utf-8")
    raw = extract_with_regex(html)

    v = {"slug": html_path.stem}
    v["name"] = wrap(raw.get("name", ""))
    v["description"] = wrap(raw.get("description", ""))

    stat_vals = raw.get("stat_vals", [])
    v["class"] = stat_vals[0] if len(stat_vals) > 0 else ""
    v["drivetrain"] = stat_vals[1] if len(stat_vals) > 1 else ""
    v["power"] = stat_vals[2] if len(stat_vals) > 2 else ""
    v["year"] = stat_vals[3] if len(stat_vals) > 3 else ""
    v["weight"] = stat_vals[4] if len(stat_vals) > 4 else ""
    v["engine"] = wrap(stat_vals[5] if len(stat_vals) > 5 else "")
    v["image"] = raw.get("image", "")
    v["brand"] = raw.get("brand", "")

    v["speed"] = v["handling"] = v["acceleration"] = v["launch"] = v["braking"] = v["offroad"] = v["pi"] = ""

    specs = []
    for s in raw.get("specs", []):
        sn = s["spec"]
        if sn == "Speed": v["speed"] = s["value"]
        elif sn == "Handling": v["handling"] = s["value"]
        elif sn == "Acceleration": v["acceleration"] = s["value"]
        elif sn == "Launch": v["launch"] = s["value"]
        elif sn == "Braking": v["braking"] = s["value"]
        elif sn == "Off-Road": v["offroad"] = s["value"]
        elif "PI" in sn: v["pi"] = s["value"]
        specs.append({"spec": wrap(s["spec"]), "value": s["value"], "notes": wrap(s["notes"])})
    v["specs"] = specs

    v["pros"] = wrap_list(raw.get("pros", []))
    v["cons"] = wrap_list(raw.get("cons", []))

    tuning = []
    for card in raw.get("tuning", []):
        rows = [{"key": wrap(r["key"]), "value": r["value"]} for r in card.get("rows", [])]
        tuning.append({"title": wrap(card["title"]), "rows": rows})
    v["tuning"] = tuning

    v["acquisition"] = [{"title": wrap(c["title"]), "body": wrap(c["body"])} for c in raw.get("acquisition", [])]

    v["events"] = [{"type": wrap(e["type"]), "rating": wrap(e["rating"]), "notes": wrap(e["notes"])} for e in raw.get("events", [])]

    v["relatedGuides"] = [{"title": wrap(g["title"]), "description": wrap(g["description"]), "url": g["url"]} for g in raw.get("relatedGuides", [])]

    v["mapLocations"] = [{"title": wrap(loc["title"]), "description": wrap(loc["description"]), "url": loc["url"]} for loc in raw.get("mapLocations", [])]

    v["history"] = wrap_list(raw.get("history", []))
    v["drivingImpressions"] = wrap_list(raw.get("drivingImpressions", []))
    v["upgradeGuide"] = wrap_list(raw.get("upgradeGuide", []))
    v["drivingTips"] = wrap_list(raw.get("drivingTips", []))

    v["similarCars"] = []
    for sc in raw.get("similarCars", []):
        v["similarCars"].append({"name": sc["name"], "slug": sc["slug"], "meta": sc["meta"]})

    return v


def main():
    files = sorted(VEHICLES_DIR.glob("*.html"))
    for f in files:
        try:
            v = build_vehicle_json(f)
            out_path = DATA_DIR / f"{f.stem}.json"
            with open(out_path, "w", encoding="utf-8") as fp:
                json.dump(v, fp, ensure_ascii=False, indent=2)
            print(f"  OK: {f.stem}.json")
        except Exception as e:
            print(f"  FAIL: {f.name} — {e}")
            import traceback; traceback.print_exc()
    print(f"\nDone: {len(files)} vehicle JSON files written to {DATA_DIR}")


if __name__ == "__main__":
    main()
