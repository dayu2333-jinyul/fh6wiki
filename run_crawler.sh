#!/bin/bash
# FH6 内容爬取 + Wiki 更新 一键执行
# 用法: ./run_crawler.sh [--deploy] [--max N]
# cron 示例 (每天早上8点):
#   0 8 * * * cd /Users/jin/Desktop/sites/内容站/fh6wiki && bash run_crawler.sh >> data/reddit_crawler/cron.log 2>&1

set -euo pipefail
cd "$(dirname "$0")"

MAX_POSTS=40
DEPLOY=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --deploy) DEPLOY=true; shift ;;
        --max) MAX_POSTS="$2"; shift 2 ;;
        *) shift ;;
    esac
done

now() { date '+%Y-%m-%d %H:%M:%S'; }

echo "=== FH6 Crawler Run: $(now) ==="

echo "[1/5] 爬取 FH6 全网内容..."
python3 fh6_crawler.py --max "$MAX_POSTS"

echo "[2/5] 构建 Wiki 内容索引..."
python3 fh6_indexer.py

echo "[3/5] 生成社区文章 (去重+改写)..."
python3 fh6_article_writer.py --max 8

echo "[4/5] 生成 Wiki 页面..."
python3 generate_wiki_updates.py

echo "[5/5] Git 提交..."
if git diff --quiet && git diff --cached --quiet; then
    echo "  没有新变化，跳过 commit"
else
    git add community.html news.html data/reddit_crawler/
    git commit -m "chore: auto-update FH6 community content ($(date '+%Y-%m-%d'))"
    echo "  已提交"
fi

if $DEPLOY; then
    echo "[4/4] 部署到 Cloudflare Pages..."
    # 优先用环境变量，cron 环境下自动 fallback 到硬编码 token
    export CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-cfut_MRPeEoxEvrRwdH2Wddf5iGIeuh7foQzcBdDWG8Li2ef2a8d5}"
    if [ -n "$CLOUDFLARE_API_TOKEN" ]; then
        npx wrangler pages deploy . --project-name fh6wiki-site --branch main --commit-dirty=true
        echo "  部署完成"
    else
        echo "  [WARN] 未设置 CLOUDFLARE_API_TOKEN，跳过部署"
    fi
fi

echo "=== 完成: $(now) ==="
