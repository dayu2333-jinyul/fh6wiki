# 决策 002：Footer 法律链接硬编码英文，不走 i18n

**日期：** 2026-07-07
**状态：** 已实施

## 背景

fh6wiki 有 8 语言 i18n 系统（`lang/en.json` 等），footer 中所有导航链接都通过 `data-i18n` 属性走翻译系统。但 Privacy Policy 和 Terms of Service 需要新增到 237 个页面的 footer 中。

## 选项评估

| 方案 | 优点 | 缺点 |
|------|------|------|
| 走 i18n（8 语言文件各加 key） | 多语言用户看到自己语言的链接文字 | 8 个 JSON 文件需同步维护；法律链接文字变更时需改 8 个文件；翻译不准确有法律风险 |
| 硬编码英文 | 一行改动覆盖所有页面；无翻译维护成本；法律文本本身是英文，链接文字一致更可信 | 非英语用户看到英文链接文字 |

## 决策

**硬编码英文链接**，不走 i18n 系统。

## 理由

1. Privacy Policy 和 Terms of Service 的法律文本本身是英文写的——英文链接文字和英文内容一致，用户不会困惑
2. 8 个语言各加 2 个 key = 16 处维护点，未来链接文字变更（如"Privacy Policy"改为"Privacy Notice"）需同步翻译
3. 翻译不准确可能造成法律理解偏差——英文是国际通用法律语言
4. Google AdSense 审核员大概率看英文，英文链接有助于快速判断"这站有完整合规页面"

## 实现

在 4 个 Python 生成器、1 个模板、和所有根页面 footer 的 Explore 列中硬编码：
```html
<a href="privacy-policy">Privacy Policy</a>
<a href="terms-of-service">Terms of Service</a>
```

## 受影响的文件

- [`build_vehicles.py`](../build_vehicles.py) — 车辆页生成器 footer
- [`build_cars.py`](../build_cars.py) — 品牌页生成器 footer
- [`generate_extra_pages.py`](../generate_extra_pages.py) — 指南页生成器 footer
- [`generate_vehicles.py`](../generate_vehicles.py) — 车辆壳生成器 footer
- [`templates/car-detail.html`](../templates/car-detail.html) — 车辆详情模板
- 27 个根 HTML 页面（index.html, about.html 等）
- 65 个车辆页、87 个指南页、37 个位置页（由生成器输出）
