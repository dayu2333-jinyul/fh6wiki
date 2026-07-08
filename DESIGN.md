---
version: alpha
name: FH6 Wiki
description: 赛车游戏 Wiki — 速度感、精准、机械美学
colors:
  primary: "#FF6B35"
  secondary: "#A0A0B0"
  tertiary: "#7C3AED"
  neutral: "#0B0B14"
  surface: "#14142A"
  surface_elevated: "#181835"
  border: "#2A2A3A"
typography:
  h1:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
    fontSize: 2.25rem
    fontWeight: 700
  h2:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
    fontSize: 1.625rem
    fontWeight: 600
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
    fontSize: 1rem
    lineHeight: 1.7
  caption:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
    fontSize: 0.875rem
    lineHeight: 1.5
rounded:
  sm: 6px
  md: 10px
  lg: 14px
spacing:
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
---

# FH6 Wiki — 设计系统

> 给 AI 编码 Agent 读的设计规范。每次生成或修改 UI 前，Agent 必须逐段理解本文件的约束。
> 版本: 2.0 | 最后更新: 2026-06-09

---

## 1. 视觉主题与氛围

**一句话**: 赛车游戏 Wiki — 速度感、精准、机械美学。

- **密度**: 中高。玩家来查车辆数据、调校参数、赛道攻略，信息密度要够。
- **气质**: 现代竞速文化 + 工业机械感。橙色主色传递速度和能量，深色背景模拟车库/赛道的沉浸感。
- **情绪**: 专业、可信、硬核竞速社区感。不要卡通化，不要街机感。

---

## 2. 色彩系统

| Token | Hex | 用途 |
|-------|-----|------|
| `--color-bg` | `#0b0b14` | 页面底色 |
| `--color-surface` | `#14142a` | 卡片、模态框 |
| `--color-surface-elevated` | `#181835` | 悬浮态表面 |
| `--color-border` | `#2a2a3a` | 默认边框 |
| `--color-border-hover` | `#ff6b35` | hover 态边框 |
| `--color-primary` | `#ff6b35` | 主强调色 |
| `--color-primary-hover` | `#e85d2a` | 主色 hover |
| `--color-primary-muted` | `rgba(255,107,53,0.12)` | 主色弱化背景 |
| `--color-text` | `#e0e0e0` | 正文 |
| `--color-text-heading` | `#ffffff` | 标题 |
| `--color-text-muted` | `#a0a0b0` | 辅助文字 |
| `--color-text-dim` | `#6a6a7a` | 禁用/占位文字 |
| `--color-danger` | `#ef4444` | 删除/危险 |
| `--color-warning` | `#f59e0b` | 警告 |
| `--color-success` | `#22c55e` | 成功 |

**约束**: 主色只做强调，不做大面积背景。正文不用纯白。卡片背景统一 `#14142a`。渐变只用暗色调。

---

## 3. 排版规则

字体: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`（零 Web Font 请求）

| 层级 | 字号 | 字重 | 行高 | 用途 |
|------|------|------|------|------|
| Hero | 40px | 700 | 1.2 | 首页大标题 |
| H1 | 32px | 700 | 1.3 | 页面标题 |
| H2 | 22px | 600 | 1.4 | Section 标题（带左侧 3px 橙色竖线） |
| H3 | 17px | 600 | 1.5 | 卡片内标题 |
| Body | 15px | 400 | 1.65 | 正文 |

**约束**: 标题左对齐（Hero 除外）。H2 带左侧 3px 主色竖线。正文行高 ≥ 1.6。不用 italic 做正文强调。

---

## 4. 组件样式

**按钮**: 橙色实色背景 `#ff6b35`，hover `#e85d2a`，只做 translateY(-1px) 不 scale。次按钮透明背景 + 边框。

**卡片**: 背景 `#14142a`，边框 `#2a2a3a`，圆角 10px。hover 橙色边框 + translateY(-3px)。

**导航**: 粘性定位 + 毛玻璃。激活态橙色文字 + 弱橙色背景。

**表格**: 表头深色背景 + 橙色文字。行 hover 弱橙色背景。

---

## 5. 布局原则

间距 4px 倍数: `--space-xs:4px` `--space-sm:8px` `--space-md:16px` `--space-lg:24px` `--space-xl:40px` `--space-2xl:64px`

内容最大宽度 1040px。卡片网格 `repeat(auto-fill, minmax(300px, 1fr))`，gap 20px。

---

## 6. 深度与层级

Z-index: 导航 10 > 下拉 20 > 浮动按钮 45 > 底部导航 50 > Toast 100 > 命令面板 200

圆角: 按钮 8px, 卡片 10px, 模态框 14px, 标签 12px 胶囊

---

## 7. 该做和不该做

### ✅ 该做
- `#ff6b35` 做视觉锚点，每视口 1-3 处
- 卡片 hover 橙色边框
- 数据高亮用橙色
- SVG 图标继承 `currentColor`

### ❌ 不该做
- 不用绿色/蓝色做强调（这是橙色主题站）
- 不用彩色渐变 Hero
- 不用弹性缓动动画 (`cubic-bezier` 弹跳)
- 不给非交互元素加动画
- 不用 emoji 替代图标
- 不引入第三方 CSS 框架

---

## 8. 响应式行为

≥901px 全布局 | 769-900px 平板 2 列 | 601-768px 汉堡菜单 + 底部导航 | ≤600px 全单列

---

## 9. Agent 提示指南

**颜色速查**: 背景 `#0b0b14` | 卡片 `#14142a` | 边框 `#2a2a3a` | 主色 `#ff6b35` | 标题 `#fff` | 正文 `#e0e0e0` | 辅助 `#a0a0b0`

**修改前检查**: 无蓝/绿强调色 | 卡片背景 `#14142a` | 边框 `#2a2a3a` | 按钮无 scale 动画 | 无第三方 CSS
