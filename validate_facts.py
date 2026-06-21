#!/usr/bin/env python3
"""fh6wiki 事实一致性校验 — 合同-提交-投影链的审查层
用法: python3 validate_facts.py [--html] [--strict]
      默认只检查 data JSON 内部一致性。--html 同时检查 HTML 页面。
"""
import json, re, sys, os
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
ENTITIES = json.loads((ROOT / ".site-facts" / "ENTITIES.json").read_text())
PLAYBOOK = json.loads((ROOT / ".site-facts" / "SITE_PLAYBOOK.json").read_text())


def check_data_consistency():
    """data JSON 内部一致性 — 同一辆车在不同文件里数据一致"""
    issues = []

    # PI 合理性: 同 class 内 PI 不应偏离均值太远
    class_pis = defaultdict(list)
    for v in ENTITIES["vehicles"]:
        class_pis[v["class"]].append((v["slug"], int(v["pi"])))
    for cls, pis in class_pis.items():
        if len(pis) < 2:
            continue
        avg = sum(p[1] for p in pis) / len(pis)
        for slug, pi in pis:
            if abs(pi - avg) > 150:
                issues.append({
                    "severity": "low", "dimension": "属性一致性",
                    "entity": slug,
                    "detail": f"PI {pi} 在 {cls} 级中偏离均值 {avg:.0f} 超过 150"
                })

    # 检查同一品牌下是否有重复 slug
    seen = {}
    for v in ENTITIES["vehicles"]:
        if v["slug"] in seen:
            issues.append({
                "severity": "critical", "dimension": "属性一致性",
                "entity": v["slug"],
                "detail": f"重复 slug — 出现在 {seen[v['slug']]} 和当前条目"
            })
        seen[v["slug"]] = v["name"]

    return issues


def check_html_pages():
    """HTML 页面中的事实断言 vs data JSON"""
    issues = []
    entities = {v["slug"]: v for v in ENTITIES["vehicles"]}

    # 检查品牌页
    for bf in (ROOT / "brands").glob("*.html"):
        html = bf.read_text()
        brand_name = bf.stem.replace("-", " ")

        brand_vehicles = [
            v for v in ENTITIES["vehicles"]
            if v["brand"].lower() == brand_name.lower()
        ]

        for v in brand_vehicles:
            # 多种匹配方式：slug 中出现、model 名出现、全名出现
            slug_part = v["slug"].replace("-", " ")
            model_name = v["name"].replace(v["brand"] + " ", "", 1)  # 去掉品牌前缀
            name_ok = (
                v["slug"] in html.lower()
                or slug_part in html.lower()
                or model_name.lower() in html.lower()
                or v["name"].lower() in html.lower()
            )
            if not name_ok:
                issues.append({
                    "severity": "high", "dimension": "品牌归属",
                    "entity": v["slug"],
                    "detail": f"brands/{bf.name} 中未找到 {v['name']} 的引用"
                })

    # 检查车辆页
    for vf in (ROOT / "vehicles").glob("*.html"):
        html = vf.read_text()
        slug = vf.stem
        if slug not in entities:
            continue
        v = entities[slug]

        # PI — 匹配 JSON-LD 中的结构化数据（不含升级后预估值）
        pi_matches = re.findall(r'"Performance Index","value":"(\d{3,4})"', html)
        if not pi_matches:
            # fallback: specs table 中的 "PI (Stock)"
            pi_matches = re.findall(r'PI \(Stock\)</td><td>(\d{3,4})', html)
        if pi_matches and pi_matches[0] != v["pi"]:
            issues.append({
                "severity": "critical", "dimension": "属性一致性",
                "entity": slug,
                "detail": f"PI 不一致: HTML={pi_matches[0]}, data={v['pi']}"
            })

        # Power — 从 JSON-LD 结构化数据提取
        hp_matches = re.findall(r'"Power","value":"([\d,]+)\s*hp"', html)
        if not hp_matches:
            hp_matches = re.findall(r'(\d{1,3}(?:,\d{3})*)\s*hp', html)
        if hp_matches:
            html_hp = hp_matches[0].replace(",", "")
            data_hp = v["power"].split()[0].replace(",", "")
            if html_hp != data_hp:
                issues.append({
                    "severity": "critical", "dimension": "属性一致性",
                    "entity": slug,
                    "detail": f"Power 不一致: HTML={hp_matches[0]}hp, data={v['power']}"
                })

        # Class
        cls_matches = re.findall(r'Class[:\s]*([SDABC][12]?)', html)
        if cls_matches and cls_matches[0] != v["class"]:
            issues.append({
                "severity": "critical", "dimension": "属性一致性",
                "entity": slug,
                "detail": f"Class 不一致: HTML={cls_matches[0]}, data={v['class']}"
            })

    return issues


def run():
    strict = "--strict" in sys.argv
    check_html = "--html" in sys.argv or strict

    all_issues = check_data_consistency()
    if check_html:
        all_issues.extend(check_html_pages())

    sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    all_issues.sort(key=lambda i: sev_order.get(i["severity"], 99))

    blocking = [i for i in all_issues if i["severity"] in ("critical", "high")]

    report = {
        "site": "fh6wiki.com",
        "checked_at": "2026-06-20",
        "total_entities": len(ENTITIES["vehicles"]),
        "html_checked": check_html,
        "issues_count": len(all_issues),
        "blocking_count": len(blocking),
        "has_blocking": len(blocking) > 0,
        "issues": all_issues,
        "dimension_results": _dimension_summary(all_issues),
    }

    out = ROOT / ".site-facts" / "review_report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))

    print(f"fh6wiki 事实审查 — {len(all_issues)} 问题 ({len(blocking)} 阻断)")
    for dim, r in report["dimension_results"].items():
        print(f"  {dim}: {r}")
    print(f"报告 → {out}")

    return 1 if blocking else 0


def _dimension_summary(issues):
    dims = {}
    for d in PLAYBOOK["review_dimensions"]:
        cnt = sum(1 for i in issues if i["dimension"] == d["name"])
        dims[d["name"]] = "pass" if cnt == 0 else f"发现{cnt}个问题"
    return dims


if __name__ == "__main__":
    sys.exit(run())
