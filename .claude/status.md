# FH6 Wiki — 项目状态

**更新**: 2026-08-04

## 部署

| 属性 | 值 |
|------|-----|
| 域名 | fh6wiki.com |
| 平台 | CF Pages |
| 账户 | A13 |
| 分支 | main |
| 部署工具 | `python3 ~/tools/autodeploy.py ~/Desktop/sites/内容站/fh6wiki/` |
| GSC OAuth | `~/.claude/gsc-oauth-token.json`（已缓存） |

## 页面架构

```
/                              # 首页：FH6 Wiki 入口（TDH 优化，关键词密度 5.2%，148+ guides）
/tuning-calculator/            # Tuning Calculator（3 词对齐：tuning calculator / gearing calculator / tuning calculator fh6）
/cars/                         # 85+ 车辆数据库
/map/                          # 交互式墨西哥地图（119 locations）
/guides/                       # 377 篇指南
  /guides/ferrari-fxxk-evo-tuning/  # KD 21.6, 160 sv
  /guides/seasons-guide/            # KD 30.3, 330 sv
  /guides/skill-points-guide/       # KD 31.2, 250 sv
  /guides/eliminator-guide/         # KD 26.6, 3658 词 14 H2
/brands/                       # 27 品牌页
/blog/                         # 37 篇博客
/about/ /privacy/ /terms/ /404/
```

## 最近 SEO 改造（2026-08-04）

| 改造项 | 详情 | 状态 |
|--------|------|------|
| 首页 TDH | Title 56chars, 关键词密度 4.85%, Schema fake data 修复 | ✅ |
| Tuning Calculator | 3 关键词对齐, H1/H2/Description/Schema 全改 | ✅ |
| 3 流量页 On-Page | Ferrari FXX-K Evo / Seasons / Skill Points TDH 对齐 | ✅ |
| Eliminator Guide 扩写 | 2690→3658 词, 新增 4 H2, 覆盖 10/10 搜索意图 | ✅ |
| hreflang 清理 | 582 文件删除 6 种非英语言标签, 仅保留 en+x-default | ✅ |
| GSC 重新抓取 | 首页 + Tuning Calculator + Eliminator Guide 已提交 Indexing API | ✅ |

## Schema 数据

| 页面 | Schema 类型 | 状态 |
|------|------------|------|
| 首页 | WebSite | ✅ |
| Tuning Calculator | WebApplication | ✅ |
| Ferrari Tune | Article | ✅ |
| Seasons Guide | Article | ✅ |
| Skill Points Guide | Article | ✅ |
| Eliminator Guide | FAQPage + Article | ✅ |

## 关键 SEO 数据

| 指标 | 值 |
|------|-----|
| 总页面数 | ~500（377 guides + 27 brands + 37 blog + 静态页） |
| DR | 0（待建外链） |
| 月均流量 | ~4,500 |
| 目标关键词 | fh6 (+ FH6 变体), forza horizon 6 tuning calculator (KD 25.1, 1360 sv), fh6 tuning calculator (790 sv), gearing calculator fh6 (210 sv) |

## 外链建设

| 平台 | DR | 链接数 | 指向页面 | 状态 |
|------|-----|--------|---------|------|
| Dev.to | 91 | 8 dofollow | tuning-calculator, cars, map, guides | ✅ 已发布 |
| GitHub | ~96 | 1 dofollow | fh6wiki.com | ✅ 已存 |
| GTPlanet | ~70 | 1 评论（预热） | 纯讨论，无链接 | ✅ 首条已发 |
| Reddit | ~92 | 3 评论待发（预热） | 纯讨论，无链接 | 🔴 待手动发，`~/Desktop/sites/backlinks/fh6wiki-reddit-warmup-batch3.md` |
| Discord | — | 未加入 | — | 🔴 待加入 3 个服务器 |
| HackerNews | ~93 | 0 | — | ⏳ 待发布 |
| GameFAQs | ~80 | 0 | — | ⏳ 待研究 |

### Discord 目标服务器

| # | 服务器 | 邀请 |
|---|--------|------|
| 1 | Forza Official | `discord.gg/forza` |
| 2 | r/ForzaHorizon | Reddit 侧边栏 |
| 3 | Forza Horizon Touge | `discord.me/forzahorizontouge` |

## 待推进

- [ ] Reddit `Leading_Guest7069` 继续养号（还需 ~7 条）→ 攒满 15 条后带链接
- [ ] GTPlanet 继续参与交互（还需 ~9 条）→ 签名档加链接
- [ ] Discord 3 个服务器加入 + 首次发言
- [ ] AdSense 接入（目标流量 >10,000/月）
- [ ] 游戏目录站收录（CrazyGames/Poki 等）
- [ ] Dev.to 第 2 篇文章（选 Eliminator Guide 或 Car Tier List）
