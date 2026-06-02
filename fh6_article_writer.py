#!/usr/bin/env python3
"""FH6 文章生成引擎 — 抓取原文 → 去重比对 → Anti-AI 改写 → 生成可发布文章。

流程:
  1. 从 fh6_posts.json 读取新收录的 URL
  2. 尝试抓取原文全文（Reddit 被封锁则用搜索摘要）
  3. 与 Wiki 已有文章做 Jaccard 相似度比对
  4. 相似度 < 20% → 新内容，进入改写流程
  5. 相似度 20-40% → 候选更新，标记为"可补充已有页面"
  6. 相似度 > 40% → 跳过，已覆盖

输出: data/reddit_crawler/generated_articles/
用法: python fh6_article_writer.py [--max N] [--dry-run]
"""

import json
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

from fh6_indexer import INDEX_FILE, check_similarity, extract_text, normalize

SCRIPT_DIR = Path(__file__).resolve().parent
POSTS_FILE = SCRIPT_DIR / "data" / "reddit_crawler" / "fh6_posts.json"
OUTPUT_DIR = SCRIPT_DIR / "data" / "reddit_crawler" / "generated_articles"
STATE_FILE = SCRIPT_DIR / "data" / "reddit_crawler" / "generated_state.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

FETCH_TIMEOUT = 15
BLOCKED_DOMAINS = {"reddit.com", "redditstatic.com"}

TRANSITIONS = [
    "Honestly", "Anyway", "Tbh", "So here's the thing",
    "Here's what I found", "The short version", "Long story short",
    "If you're wondering", "Here's the deal",
    "Something worth mentioning", "One thing I noticed",
    "Keep in mind",
]

AI_PATTERNS = [
    (r"\b(however|moreover|furthermore|nevertheless|consequently)\b", ""),
    (r"\b(it is important to note that|it should be noted that|it is worth noting that)\b", ""),
    (r"\b(in conclusion|to summarize|in summary)\b", ""),
    (r"\b(firstly|secondly|thirdly|fourthly|fifthly)\b", ""),
    (r"\b(one must consider|it is essential to)\b", ""),
]


def load_generated_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"generated_ids": [], "total_generated": 0}


def save_generated_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


def is_blocked(url: str) -> bool:
    return any(d in url for d in BLOCKED_DOMAINS)


def fetch_page(url: str) -> tuple[str, str]:
    if is_blocked(url):
        return "", ""

    try:
        resp = requests.get(url, headers=HEADERS, timeout=FETCH_TIMEOUT)
        if resp.status_code != 200:
            return "", ""

        html = resp.text
        title_match = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE)
        title = title_match.group(1).strip() if title_match else ""
        title = re.sub(r"\s*[-|].*$", "", title).strip()

        body = extract_text(html)
        if len(body) < 200:
            return title, ""
        return title, body

    except Exception:
        return "", ""


def anti_ai_rewrite(title: str, content: str) -> str:
    if len(content) < 100:
        return content

    text = content
    for pattern, _ in AI_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

    if len(sentences) < 3:
        return content

    keep_ratio = random.uniform(0.80, 0.90)
    kept = [s for s in sentences if random.random() < keep_ratio]
    if len(kept) < 3:
        kept = sentences[:5]

    paragraphs = []
    i = 0
    while i < len(kept):
        chunk_size = random.randint(2, 5)
        chunk = kept[i : i + chunk_size]
        if chunk:
            para = " ".join(chunk)
            if random.random() < 0.30:
                intro = random.choice(TRANSITIONS)
                para = f"{intro}, {para[0].lower() + para[1:]}"
            paragraphs.append(para)
        i += chunk_size

    if random.random() < 0.20 and len(paragraphs) > 2:
        random.shuffle(paragraphs)

    result_parts = []
    comments_pool = [
        "Not gonna lie, this part surprised me.",
        "I didn't expect this to be so useful.",
        "This is the kind of thing most guides skip over.",
        "Worth paying attention to this bit.",
        "Took me a while to figure this one out tbh.",
        "Honestly this makes a bigger difference than you'd think.",
    ]
    for j, para in enumerate(paragraphs):
        result_parts.append(para)
        if j < len(paragraphs) - 1 and random.random() < 0.15:
            result_parts.append(random.choice(comments_pool))

    return "\n\n".join(result_parts)


def generate_article_html(title: str, rewritten_body: str, source_url: str, source_label: str) -> str:
    safe_title = re.sub(r'[<>"&]', "", title)
    now = datetime.now().strftime("%Y-%m-%d")
    meta_desc = rewritten_body[:150].replace('"', "'").replace("\n", " ")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{safe_title} - FH6 Wiki</title>
  <meta name="description" content="{meta_desc}">
  <link rel="stylesheet" href="../css/style.css">
  <link rel="icon" type="image/x-icon" href="../images/favicon.ico">
  <meta property="og:title" content="{safe_title}">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:type" content="article">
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
  <main class="article-content">
    <article>
      <header class="article-header">
        <h1>{safe_title}</h1>
        <div class="article-meta">
          <span>来源: <a href="{source_url}" rel="nofollow noopener">{source_label}</a></span>
          <span>更新: {now}</span>
        </div>
      </header>
      <div class="article-body">
{rewritten_body}
      </div>
      <footer class="article-footer">
        <p class="disclaimer">本文内容整理自社区讨论，仅供 FH6 玩家参考。原文: <a href="{source_url}" rel="nofollow noopener">{source_label}</a></p>
      </footer>
    </article>
  </main>
  <footer class="site-footer">
    <p>&copy; 2026 FH6 Wiki. Community-sourced content.</p>
  </footer>
</body>
</html>"""


CAT_ARTICLE_TITLES = {
    "tips_guides": "FH6 Tips & Tricks from the Community",
    "new_cars": "FH6 Best Cars: Community Picks & Tier List Discussion",
    "game_features": "FH6 Gameplay Features: What Players Are Saying",
    "map_locations": "FH6 Map & Locations: Japan Exploration Guide",
    "events_modes": "FH6 Events & Multiplayer Modes Overview",
    "bugs_issues": "FH6 Known Issues & Community Fixes",
    "release_info": "FH6 Release News & Updates Roundup",
    "general": "FH6 Community Discussion Highlights",
}


def merge_snippets(posts: list[dict]) -> str:
    """合并多篇帖子的摘要为长文"""
    parts = []
    for p in posts[:8]:
        snippet = p.get("body_preview", "")
        title = p.get("title", "")
        if len(snippet) > 40:
            parts.append(snippet)
        elif len(title) > 20:
            parts.append(title)
    return "\n\n".join(parts)


def process_posts(max_articles: int = 5, dry_run: bool = False) -> list[dict]:
    if not POSTS_FILE.exists():
        print("[ERROR] 没有爬虫数据，请先运行 fh6_crawler.py")
        return []

    if not INDEX_FILE.exists():
        print("[ERROR] 没有 Wiki 索引，请先运行 fh6_indexer.py")
        return []

    posts = json.loads(POSTS_FILE.read_text())
    state = load_generated_state()
    generated: list[dict] = []

    # 按分类分组，每组取有实质内容的帖子
    by_cat: dict[str, list] = {}
    for p in posts:
        if p["id"] in state["generated_ids"]:
            continue
        for c in p.get("categories", ["general"]):
            by_cat.setdefault(c, []).append(p)

    # 优先处理内容最多的分类
    cat_order = sorted(by_cat.keys(), key=lambda c: len(by_cat[c]), reverse=True)

    print(f"[INFO] 按分类分组生成文章，目标产出: {max_articles} 篇\n")

    for cat in cat_order:
        if len(generated) >= max_articles:
            break

        cat_posts = by_cat[cat]
        # 筛选有实质内容的帖子
        useful = [p for p in cat_posts if len(p.get("body_preview", "")) > 40]
        if len(useful) < 2:
            continue

        print(f"[{len(generated)+1}/{max_articles}] 分类: {cat} ({len(useful)}篇)")

        # 合并摘要为长文
        merged = merge_snippets(useful)
        if len(merged) < 300:
            print(f"  合并后仅 {len(merged)} 字符，跳过")
            for p in cat_posts:
                state["generated_ids"].append(p["id"])
            continue

        # 去重检查
        norm_content = normalize(merged)[:3000]
        matches = check_similarity(norm_content, threshold=0.20)

        if matches and matches[0]["similarity"] >= 0.40:
            print(f"  [SKIP] 与已有内容高度相似: {matches[0]['title']} ({matches[0]['similarity']:.0%})")
            for p in cat_posts:
                state["generated_ids"].append(p["id"])
            continue

        if matches:
            print(f"  [NOTE] 可补充: {matches[0]['title']} ({matches[0]['similarity']:.0%})")

        # Anti-AI 改写
        article_title = CAT_ARTICLE_TITLES.get(cat, f"FH6 {cat} Community Discussion")
        rewritten = anti_ai_rewrite(article_title, merged)
        if len(rewritten) < 300:
            print(f"  [SKIP] 改写后仅 {len(rewritten)} 字符")
            for p in cat_posts:
                state["generated_ids"].append(p["id"])
            continue

        print(f"  [OK] 合并 {len(useful)} 篇 {len(merged)} 字符 → 改写 {len(rewritten)} 字符")

        # 收集来源链接
        sources = []
        for p in useful[:5]:
            sources.append(f"- [{p['title'][:60]}...]({p['url']})")

        source_section = "\n".join(sources)
        full_body = f"{rewritten}\n\n---\n\n**参考来源:**\n\n{source_section}"

        if not dry_run:
            slug = re.sub(r"[^a-z0-9]+", "-", article_title.lower()).strip("-")[:60]
            article_path = OUTPUT_DIR / f"{slug}.html"
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

            source_url = useful[0].get("url", "")
            source_label = useful[0].get("source", "Community")
            article_path.write_text(generate_article_html(
                article_title, full_body, source_url, source_label
            ))

            meta = {
                "id": f"cat-{cat}-{datetime.now().strftime('%Y%m%d')}",
                "title": article_title,
                "category": cat,
                "source_count": len(useful),
                "merged_len": len(merged),
                "rewritten_len": len(rewritten),
                "matches": matches[:3],
                "article_path": str(article_path.relative_to(SCRIPT_DIR)),
                "generated_at": datetime.now().isoformat(),
            }
            generated.append(meta)
            print(f"  → {article_path}")

        for p in cat_posts:
            state["generated_ids"].append(p["id"])

    if generated and not dry_run:
        save_generated_state(state)
        (OUTPUT_DIR / "generation_log.json").write_text(
            json.dumps(generated, indent=2, ensure_ascii=False)
        )

    print(f"\n[OK] 本次生成 {len(generated)} 篇文章")
    return generated


def main():
    max_articles = 5
    dry_run = "--dry-run" in sys.argv
    for i, arg in enumerate(sys.argv):
        if arg == "--max" and i + 1 < len(sys.argv):
            max_articles = int(sys.argv[i + 1])

    print(f"[INFO] FH6 文章生成引擎 (模式: {'预览' if dry_run else '正式'}, 最多 {max_articles} 篇)\n")
    process_posts(max_articles, dry_run)


if __name__ == "__main__":
    main()
