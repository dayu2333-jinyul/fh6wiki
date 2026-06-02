#!/usr/bin/env python3
"""FH6 Wiki 内容索引器 — 扫描全站 HTML，生成去重比对用的内容指纹索引。

输出: data/reddit_crawler/wiki_content_index.json
用法:
  python fh6_indexer.py              # 构建/重建索引
  python fh6_indexer.py --check "文本" # 检查相似度
  python fh6_indexer.py --topics     # 查看已有话题分布
"""

import json
import re
import sys
from collections import Counter
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
INDEX_FILE = SCRIPT_DIR / "data" / "reddit_crawler" / "wiki_content_index.json"

SKIP_TAGS = {"script", "style", "nav", "footer", "noscript", "code", "pre"}
SKIP_FILES = {"404.html", "privacy-policy.html", "contact.html", "404.html",
              "news.html", "community.html"}
SKIP_DIRS = {"data", "node_modules", ".git", "templates"}


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text_parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        if self.skip_depth == 0:
            stripped = data.strip()
            if stripped:
                self.text_parts.append(stripped)


def extract_text(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    return " ".join(parser.text_parts)


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def word_ngrams(text: str, n: int = 3) -> set[str]:
    words = text.split()
    if len(words) < n:
        return {text}
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


def jaccard(set_a: set, set_b: set) -> float:
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


def build_index() -> dict:
    pages = []
    html_files = []
    for f in SCRIPT_DIR.rglob("*.html"):
        rel = f.relative_to(SCRIPT_DIR)
        parts = rel.parts
        if parts[0] in SKIP_DIRS or rel.name in SKIP_FILES:
            continue
        html_files.append((rel, f))

    html_files.sort(key=lambda x: str(x[0]))
    print(f"[INFO] 扫描 {len(html_files)} 个 HTML 文件...")

    for rel, path in html_files:
        try:
            html = path.read_text(encoding="utf-8", errors="ignore")
            raw = extract_text(html)
            norm = normalize(raw)
            if len(norm) < 100:
                continue

            ngrams = word_ngrams(norm, n=3)
            title_match = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE)
            title = title_match.group(1).strip() if title_match else rel.stem

            pages.append({
                "path": str(rel),
                "title": title[:200],
                "text_len": len(norm),
                "word_count": len(norm.split()),
                "ngram_count": len(ngrams),
                "ngrams_sample": sorted(list(ngrams))[:500],
            })

        except Exception as e:
            print(f"  [WARN] {rel}: {e}")

    index = {
        "built_at": datetime.now().isoformat(),
        "total_pages": len(pages),
        "pages": pages,
    }
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(index, indent=2, ensure_ascii=False))
    print(f"[OK] 索引完成: {len(pages)} 页 → {INDEX_FILE}")
    return index


def load_index() -> dict | None:
    if not INDEX_FILE.exists():
        return None
    return json.loads(INDEX_FILE.read_text())


def check_similarity(new_text: str, threshold: float = 0.20) -> list[dict]:
    index = load_index()
    if not index:
        print("[WARN] 索引不存在，请先运行 python fh6_indexer.py")
        return []

    new_norm = normalize(new_text)
    new_ngrams = word_ngrams(new_norm, n=3)

    if len(new_ngrams) < 5:
        return []

    matches = []
    for page in index["pages"]:
        page_ngrams = set(page.get("ngrams_sample", []))
        if not page_ngrams:
            continue
        sim = jaccard(new_ngrams, page_ngrams)
        if sim >= threshold:
            matches.append({
                "path": page["path"],
                "title": page["title"],
                "similarity": round(sim, 3),
            })

    matches.sort(key=lambda x: x["similarity"], reverse=True)
    return matches


def get_article_topics() -> Counter:
    index = load_index()
    if not index:
        return Counter()

    counter: Counter = Counter()
    for page in index["pages"]:
        words = page.get("title", "").lower().split()
        counter.update([w for w in words if len(w) > 3])
    return counter


def main():
    if "--check" in sys.argv:
        idx = sys.argv.index("--check")
        test = " ".join(sys.argv[idx + 1:])
        matches = check_similarity(test)
        print(f"\n相似度检查 ({len(test)} 字符):")
        for m in matches[:5]:
            print(f"  {m['similarity']:.0%} | {m['title']} ({m['path']})")
        if not matches:
            print("  没有相似内容 (>20%)")
        return

    if "--topics" in sys.argv:
        topics = get_article_topics()
        print("\n已有文章高频主题:")
        for word, count in topics.most_common(30):
            print(f"  {word}: {count}篇")
        return

    build_index()


if __name__ == "__main__":
    main()
