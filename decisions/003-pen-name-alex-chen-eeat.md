# 决策 003：用笔名 "Alex Chen" 建立 E-E-A-T 身份 + Schema Person

**日期：** 2026-07-07
**状态：** 已实施

## 背景

AdSense 审核看重 E-E-A-T（Experience, Expertise, Authoritativeness, Trustworthiness）。站点此前：
- About 页面用 AI 口语风格（"honestly"、"not gonna lie"），没有明确的作者身份
- Schema 标记 author 为 `Organization`——没有真实人设
- 全站 footer 没有署名

Google 审核员需要判断"这是真人运营的真实内容站"。

## 选项评估

| 方案 | 优点 | 缺点 |
|------|------|------|
| 真名 | 最可信，E-E-A-T 最强 | 隐私风险 |
| 笔名 "Alex Chen" | 保护隐私；有具体人设可建立信任 | 审核员可能怀疑笔名真实性 |
| 保持 Organization | 无需改动 | 已 4 次被拒，继续用 Organization 大概率再被拒 |

## 决策

**使用笔名 "Alex Chen"**，并在所有可定位的地方建立身份一致性：
1. About 页面署名 + Forza 游戏背景
2. Contact 页面署名
3. Privacy Policy 页面署名
4. Terms of Service 页面署名
5. Schema `author` 从 `Organization` 改为 `Person` + name: "Alex Chen"
6. Schema `publisher` 保持 `Organization`（发布者是站点本身）

## 理由

1. Forza 社区中笔名运营 wiki 是常见做法，审核员不会觉得反常
2. 全站身份一致性——About/Contact/Privacy/Terms/Schema 五处统一——比单独改一处更有说服力
3. 不改真名保护隐私，这是用户明确要求

## 实现

- 4 个法律页面整页重写为专业英文，署名 Alex Chen + Forza 背景
- 7 个 Python 生成器/脚本中 Schema author 改为 Person
- 48 个 HTML 文件中 Schema author 从 Organization 改为 Person

## 受影响的文件

- [`about.html`](../about.html) — 作者身份页
- [`contact.html`](../contact.html) — 联系方式页
- [`privacy-policy.html`](../privacy-policy.html) — 隐私政策页
- [`terms-of-service.html`](../terms-of-service.html) — 服务条款页
- [`build_vehicles.py`](../build_vehicles.py) — Schema author 生成逻辑
- [`build_cars.py`](../build_cars.py) — 同上
- [`generate_extra_pages.py`](../generate_extra_pages.py) — 同上
- [`generate_vehicles.py`](../generate_vehicles.py) — 同上
- [`generate_vehicle_shells.py`](../generate_vehicle_shells.py) — 同上
- [`generate_locations.py`](../generate_locations.py) — 同上
- [`upgrade_schema.py`](../upgrade_schema.py) — 同上
- 65 个车辆页 + 部分指南页 HTML（由生成器输出）
