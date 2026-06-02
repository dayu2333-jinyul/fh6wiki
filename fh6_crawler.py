#!/usr/bin/env python3
"""FH6 全网内容爬虫 — 用 DuckDuckGo 搜索 FH6/Forza Horizon 6 相关内容。

数据源: Reddit、Steam、Forza 官方论坛、游戏新闻站
输出: data/reddit_crawler/fh6_posts.json + summary.md + news.html
用法: python fh6_crawler.py [--max N] [--summary-only] [--gen-html]

依赖: pip install ddgs beautifulsoup4
"""

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from ddgs import DDGS

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / "data" / "reddit_crawler"
OUTPUT_FILE = DATA_DIR / "fh6_posts.json"
STATE_FILE = DATA_DIR / "crawler_state.json"
SUMMARY_FILE = DATA_DIR / "summary.md"
NEWS_HTML_FILE = SCRIPT_DIR / "news.html"

SEARCH_QUERIES = [
    "site:reddit.com Forza Horizon 6 tips guide",
    "site:reddit.com Forza Horizon 6 best cars",
    "site:reddit.com Forza Horizon 6 review gameplay",
    "site:reddit.com FH6 review",
    "site:reddit.com Forza Horizon 6 bug issue",
    "site:reddit.com Forza Horizon 6 map location Japan",
    "site:forums.forza.net FH6 car list",
    "site:forums.forza.net Forza Horizon 6 guide",
    "site:steamcommunity.com Forza Horizon 6 guide",
    "Forza Horizon 6 tips tricks guide 2026",
    "Forza Horizon 6 best cars tier list 2026",
    "Forza Horizon 6 car list complete Japan 2026",
    "Forza Horizon 6 map guide locations 2026",
    "Forza Horizon 6 beginner guide walkthrough 2026",
    "Forza Horizon 6 tuning setup build 2026",
]

CATEGORIES = {
    "new_cars": [
        "car list", "new car", "vehicle", "cars confirmed", "car roster",
        "manufacturer", "brand", "tier list", "best cars",
    ],
    "map_locations": [
        "map", "location", "setting", "Japan", "country", "region",
        "open world", "biome", "environment", "barn find",
    ],
    "game_features": [
        "feature", "gameplay", "graphics", "physics", "engine",
        "ray tracing", "performance", "fps", "resolution",
        "customization", "upgrade", "tuning", "setup",
    ],
    "events_modes": [
        "event", "race", "mode", "multiplayer", "online", "co-op",
        "season", "festival", "challenge",
    ],
    "bugs_issues": [
        "bug", "issue", "crash", "error", "fix", "patch",
        "broken", "glitch", "stutter", "lag", "ban",
    ],
    "tips_guides": [
        "tip", "guide", "tutorial", "how to", "strategy",
        "beginner", "trick", "secret", "best way", "walkthrough",
    ],
    "release_info": [
        "release date", "announcement", "trailer", "pre order",
        "price", "edition", "deluxe", "ultimate", "game pass",
        "leak", "launch",
    ],
}

SOURCE_LABELS = {
    "reddit.com": "Reddit",
    "forums.forza.net": "Forza Forum",
    "steamcommunity.com": "Steam",
    "youtube.com": "YouTube",
    "gamesradar.com": "GamesRadar",
    "theverge.com": "The Verge",
    "kotaku.com": "Kotaku",
    "wccftech.com": "WCCFTech",
    "windowsreport.com": "Windows Report",
    "metro.co.uk": "Metro",
    "gamingbolt.com": "GamingBolt",
    "pcquest.com": "PCQuest",
    "winbuzzer.com": "WinBuzzer",
    "digitaltrends.com": "Digital Trends",
    "kboosting.com": "KBoosting",
    "forza.net": "Forza Official",
}

DELAY = 1.5


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"last_crawl": None, "seen_urls": []}


def save_state(state: dict) -> None:
    state["last_crawl"] = datetime.now(timezone.utc).isoformat()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


def load_existing_posts() -> list[dict]:
    if OUTPUT_FILE.exists():
        return json.loads(OUTPUT_FILE.read_text())
    return []


def save_posts(posts: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(posts, indent=2, ensure_ascii=False))


def url_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()[:12]


def guess_source(url: str) -> str:
    for domain, label in SOURCE_LABELS.items():
        if domain in url:
            return label
    return "Other"


def categorize_post(title: str, body: str) -> list[str]:
    text = (title + " " + (body or "")).lower()
    matched = []
    for cat, kws in CATEGORIES.items():
        if any(kw in text for kw in kws):
            matched.append(cat)
    return matched or ["general"]


def search_and_collect(max_posts: int = 60) -> list[dict]:
    state = load_state()
    all_posts: list[dict] = []
    seen_urls: set[str] = set(state.get("seen_urls", []))

    with DDGS() as ddgs:
        for query in SEARCH_QUERIES:
            if len(all_posts) >= max_posts:
                break

            print(f"[INFO] 搜索: {query[:60]}...")
            try:
                results = list(ddgs.text(query, max_results=10))
                for r in results:
                    if len(all_posts) >= max_posts:
                        break

                    href = r.get("href", "")
                    if not href or url_id(href) in seen_urls:
                        continue

                    title = r.get("title", "")[:200]
                    body = r.get("body", "")[:500]

                    post = {
                        "id": url_id(href),
                        "title": title,
                        "url": href,
                        "source": guess_source(href),
                        "date": datetime.now(timezone.utc).isoformat(),
                        "body_preview": body,
                        "categories": categorize_post(title, body),
                        "crawled_at": datetime.now(timezone.utc).isoformat(),
                    }
                    all_posts.append(post)
                    seen_urls.add(url_id(href))

                print(f"  收集 {len(all_posts)} 篇 (累计)")
                time.sleep(DELAY)

            except Exception as e:
                print(f"  [WARN] 搜索失败: {e}")
                time.sleep(5)
                continue

    return all_posts


CAT_LABELS = {
    "new_cars": "新车情报",
    "map_locations": "地图/地点",
    "game_features": "游戏特性",
    "events_modes": "赛事/模式",
    "bugs_issues": "Bug/问题",
    "tips_guides": "攻略/技巧",
    "release_info": "发售信息",
    "general": "综合",
}


def generate_summary(posts: list[dict]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"# FH6 全网爬取摘要 — {now}\n"]
    lines.append(f"共 {len(posts)} 篇相关内容\n")

    by_cat: dict[str, list] = {}
    for p in posts:
        for c in p["categories"]:
            by_cat.setdefault(c, []).append(p)

    for cat_key, label in CAT_LABELS.items():
        cat_posts = by_cat.get(cat_key, [])
        if not cat_posts:
            continue
        lines.append(f"## {label} ({len(cat_posts)}篇)\n")
        for p in cat_posts[:8]:
            source_tag = f"[{p.get('source', '?')}]"
            lines.append(f"- **[{p['title']}]({p['url']})** {source_tag}")
            if p.get("body_preview"):
                preview = p["body_preview"][:150].replace("\n", " ")
                lines.append(f"  > {preview}...")
            lines.append("")

    return "\n".join(lines)


def generate_news_html(posts: list[dict]) -> str:
    top = posts[:15]
    items_html = ""
    for p in top:
        cat_badges = " ".join(
            f'<span class="badge badge-{c}">{CAT_LABELS.get(c, c)}</span>'
            for c in p["categories"][:2]
        )
        body = (p.get("body_preview") or "")[:120]
        items_html += f"""
    <article class="news-item">
      <h4><a href="{p['url']}" target="_blank" rel="noopener">{p['title']}</a></h4>
      <div class="news-meta">
        {cat_badges}
        <span class="source">{p.get('source', '?')}</span>
        <span class="date">{p.get('date', '')[:10]}</span>
      </div>
      <p>{body}</p>
    </article>"""

    return f"""<!-- 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M')} -->
<section class="fh6-news-feed">
  <h2>FH6 社区最新动态</h2>
  <p class="news-subtitle">来自 Reddit、Forza 论坛、Steam 等社区的最新讨论和攻略</p>
  <div class="news-grid">
    {items_html}
  </div>
  <p class="news-footer">数据来源: Reddit, Forza 官方论坛, Steam, 游戏媒体 | 每日自动更新</p>
</section>"""


def main():
    max_posts = 60

    for i, arg in enumerate(sys.argv):
        if arg == "--max" and i + 1 < len(sys.argv):
            max_posts = int(sys.argv[i + 1])
        if arg == "--summary-only":
            posts = load_existing_posts()
            summary = generate_summary(posts[:40])
            SUMMARY_FILE.write_text(summary)
            print(f"[OK] 摘要已写入 {SUMMARY_FILE}")
            return
        if arg == "--gen-html":
            posts = load_existing_posts()
            html = generate_news_html(posts[:20])
            print(html)
            return

    print(f"[INFO] FH6 内容爬虫启动 — {datetime.now().isoformat()}")
    print(f"[INFO] 目标: 最多 {max_posts} 篇\n")

    new_posts = search_and_collect(max_posts)

    if new_posts:
        existing = load_existing_posts()
        existing_ids = {p["id"] for p in existing}
        unique_new = [p for p in new_posts if p["id"] not in existing_ids]

        if unique_new:
            merged = unique_new + existing
            merged.sort(key=lambda x: x.get("date", ""), reverse=True)
            save_posts(merged)

            state = load_state()
            state["seen_urls"] = [p["id"] for p in merged][:5000]
            save_state(state)

            print(f"\n[OK] 新增 {len(unique_new)} 篇，总计 {len(merged)} 篇")
        else:
            print(f"\n[OK] 没有新内容，总计 {len(existing)} 篇")
    else:
        print("\n[WARN] 未获取到任何内容")

    all_posts = load_existing_posts()
    if all_posts:
        summary = generate_summary(all_posts[:40])
        SUMMARY_FILE.write_text(summary)
        print(f"[OK] 摘要已写入 {SUMMARY_FILE}")

        html = generate_news_html(all_posts[:20])
        NEWS_HTML_FILE.write_text(html)
        print(f"[OK] 新闻 HTML 已写入 {NEWS_HTML_FILE}")


if __name__ == "__main__":
    main()
