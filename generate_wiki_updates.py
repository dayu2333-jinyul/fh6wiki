#!/usr/bin/env python3
"""FH6 Wiki 内容生成器 — 读取爬虫 JSON 数据，生成/更新 fh6wiki 的 HTML 页面。

用法: python generate_wiki_updates.py [--all] [--page community|news|snippet]

输出页面:
  community.html — 社区讨论汇总（Reddit/Steam/论坛精华帖）
  news.html       — FH6 最新动态
  data/reddit_crawler/index_snippet.html — 可嵌入首页的 HTML 片段
"""

import json
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_FILE = SCRIPT_DIR / "data" / "reddit_crawler" / "fh6_posts.json"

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

PAGE_HEADER = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="stylesheet" href="css/style.css">
  <link rel="icon" type="image/x-icon" href="images/favicon.ico">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-GFL05FEED7"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date()); gtag('config', 'G-GFL05FEED7');
  </script>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1316615621382189" crossorigin="anonymous"></script>
</head>
<body>
  <header class="site-header">
    <nav class="main-nav">
      <a href="/" class="logo">FH6 Wiki</a>
      <ul>
        <li><a href="/cars.html">车辆</a></li>
        <li><a href="/map.html">地图</a></li>
        <li><a href="/guides.html">攻略</a></li>
        <li><a href="/community.html">社区</a></li>
        <li><a href="/compare.html">对比</a></li>
      </ul>
    </nav>
  </header>
  <main class="page-content">
"""

PAGE_FOOTER = """
  </main>
  <footer class="site-footer">
    <p>&copy; 2026 FH6 Wiki. Content sourced from community discussions.</p>
  </footer>
</body>
</html>"""


def load_posts() -> list[dict]:
    if not DATA_FILE.exists():
        print(f"[ERROR] 数据文件不存在: {DATA_FILE}")
        print("  请先运行: python fh6_crawler.py")
        return []
    return json.loads(DATA_FILE.read_text())


def group_by_category(posts: list[dict]) -> dict[str, list]:
    grouped: dict[str, list] = {}
    for p in posts:
        for c in p.get("categories", ["general"]):
            grouped.setdefault(c, []).append(p)
    return grouped


def post_card(p: dict) -> str:
    badges = " ".join(
        f'<span class="badge badge-{c}">{CAT_LABELS.get(c, c)}</span>'
        for c in p.get("categories", [])[:2]
    )
    body = (p.get("body_preview") or "")[:150]
    return f"""
    <article class="post-card">
      <h3><a href="{p['url']}" target="_blank" rel="noopener">{p['title']}</a></h3>
      <div class="post-meta">
        {badges}
        <span class="source-tag">{p.get('source', '?')}</span>
      </div>
      <p class="post-excerpt">{body}</p>
    </article>"""


def generate_community_page(posts: list[dict]) -> str:
    grouped = group_by_category(posts)
    sections = ""

    order = ["tips_guides", "new_cars", "game_features", "map_locations",
             "events_modes", "bugs_issues", "release_info", "general"]

    for cat_key in order:
        cat_posts = grouped.get(cat_key, [])
        if not cat_posts:
            continue
        label = CAT_LABELS.get(cat_key, cat_key)
        cards = "\n".join(post_card(p) for p in cat_posts[:6])
        sections += f"""
    <section class="category-section">
      <h2>{label} <span class="count">({len(cat_posts)})</span></h2>
      <div class="post-grid">{cards}</div>
    </section>"""

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    return PAGE_HEADER.format(
        title="FH6 社区动态 - FH6 Wiki",
        desc="Forza Horizon 6 社区最新讨论、攻略、技巧汇总 — 来自 Reddit、Steam、Forza 论坛"
    ) + f"""
    <h1>FH6 社区动态</h1>
    <p class="page-desc">来自 Reddit、Steam、Forza 官方论坛等社区的最新讨论和攻略汇总。更新于 {now}</p>
    {sections}
    """ + PAGE_FOOTER


def generate_news_page(posts: list[dict]) -> str:
    top = posts[:20]
    cards = "\n".join(post_card(p) for p in top)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    return PAGE_HEADER.format(
        title="FH6 最新消息 - FH6 Wiki",
        desc="Forza Horizon 6 最新消息和社区讨论 — 实时追踪 Reddit、论坛、游戏媒体动态"
    ) + f"""
    <h1>FH6 最新消息</h1>
    <p class="page-desc">实时追踪 FH6 相关的最新讨论和攻略。更新于 {now}</p>
    <div class="news-feed">
      {cards}
    </div>
    """ + PAGE_FOOTER


def generate_index_snippet(posts: list[dict]) -> str:
    top = posts[:6]
    items = ""
    for p in top:
        items += f"""
      <li>
        <a href="{p['url']}" target="_blank" rel="noopener">{p['title'][:80]}</a>
        <span class="source-tag">{p.get('source', '?')}</span>
      </li>"""

    return f"""<!-- FH6 社区动态 - 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M')} -->
<section class="community-updates">
  <h2>社区最新动态</h2>
  <ul class="update-list">{items}
  </ul>
  <a href="/community.html" class="btn-more">查看更多 →</a>
</section>"""


def main():
    pages_to_gen = {"community", "news", "snippet"}
    for arg in sys.argv[1:]:
        if arg == "--page=community":
            pages_to_gen = {"community"}
        elif arg == "--page=news":
            pages_to_gen = {"news"}
        elif arg == "--page=snippet":
            pages_to_gen = {"snippet"}

    posts = load_posts()
    if not posts:
        print("[WARN] 无数据，请先运行爬虫")
        return

    if "community" in pages_to_gen:
        html = generate_community_page(posts)
        path = SCRIPT_DIR / "community.html"
        path.write_text(html)
        print(f"[OK] community.html ({len(html)} bytes)")

    if "news" in pages_to_gen:
        html = generate_news_page(posts)
        path = SCRIPT_DIR / "news.html"
        path.write_text(html)
        print(f"[OK] news.html ({len(html)} bytes)")

    if "snippet" in pages_to_gen:
        snippet = generate_index_snippet(posts)
        path = SCRIPT_DIR / "data" / "reddit_crawler" / "index_snippet.html"
        path.write_text(snippet)
        print(f"[OK] index_snippet.html ({len(snippet)} bytes)")


if __name__ == "__main__":
    main()
