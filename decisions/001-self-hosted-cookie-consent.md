# 决策 001：自建 Cookie Consent Banner，不用 CookieYes

**日期：** 2026-07-07
**状态：** 已实施

## 背景

fh6wiki.com 已 4 次被 AdSense 拒审。GDPR 合规（Cookie Consent）是 AdSense 的硬性要求，站点此前完全没有 cookie consent 实现。

## 选项评估

| 方案 | 优点 | 缺点 |
|------|------|------|
| CookieYes 免费版 | 1 行 script 标签，快速集成 | 免费版有请求量限额；依赖第三方 CDN（可能被广告拦截器屏蔽）；隐私政策需要引用第三方服务 |
| 自建 localStorage banner | 零外部依赖；无请求量限制；不受广告拦截器影响；完全控制行为 | 需要写 ~40 行 JS；功能较简单 |

## 决策

**自建 banner**，使用 `localStorage` 存储同意状态，零外部依赖。

## 理由

1. fh6wiki 是静态站，不需要复杂的 CMP 功能（IAB TCF、自动扫描等）
2. CookieYes 的 CDN (`cdn.cookieyes.com`) 可能被 uBlock Origin 等广告拦截器拦截，导致 banner 不可见——反而引发 AdSense 审核问题
3. 后期流量增长后 CookieYes 免费版可能不够用，自建方案无此限制
4. 自建方案不需要更新隐私政策来引用另一个第三方服务

## 实现

- 新建 `js/cookie-consent.js`：固定底部 banner + Accept 按钮，localStorage key `fh6wiki_cookie_consent`
- 在 4 个 Python 生成器中插入 `<script defer src="js/cookie-consent.js"></script>`
- 27 个根页面手动添加引用
- 全站 253 页均已集成

## 受影响的文件

- [`js/cookie-consent.js`](../js/cookie-consent.js) — 核心实现
- [`build_vehicles.py`](../build_vehicles.py) — 生成器（车辆页）
- [`build_cars.py`](../build_cars.py) — 生成器（品牌页）
- [`generate_extra_pages.py`](../generate_extra_pages.py) — 生成器（指南页）
- [`generate_vehicles.py`](../generate_vehicles.py) — 生成器（车辆壳）
- [`templates/car-detail.html`](../templates/car-detail.html) — 模板
- 27 个根 HTML 页面
