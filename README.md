# 🍜 food-traveler

> 美食主题旅行 skill — 每日 4-5 餐 + 餐厅 + 推荐菜 + 评分 + 点单技巧 + 用餐礼仪

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-green.svg)](https://www.python.org)

## 1 句话调用

> 任何 thread 里说 **"做个 X 美食之旅"** 或 **"以吃为主的 X 行程"** 或 **"给爸妈找好吃"**,本 skill 自动接管。

也支持:
- "吃遍 X 5 天"
- "food tour X"
- "去 X 吃"
- "川菜之旅"、"粤菜之旅"、"必吃榜之旅"

---

## ✨ 4 件套交付

| # | 交付物 | 形式 | 文件 |
|---|---|---|---|
| 1 | **餐段时间轴** | 玻璃拟态 3:4 多页 | `02_meal1.png` ... |
| 2 | **每餐 ⚠️ 注意** | 3-5 条 actionable tips | 嵌入图 |
| 3 | **餐厅打分表** | 8 大菜系 + 全球 30+ cuisine | `references/food-categories.md` |
| 4 | **美食应急卡** | 过敏 / 中毒 / 退订 / 投诉 | `examples/output/*_emergency.png` |

---

## 📦 这是什么

从用户一句"去 X 吃"开始,**全自动**产出一套可打包带走的美食手册:
- 早 / 午 / 下午茶 / 晚 / 宵夜 每餐推荐 + 评分
- 招牌菜 + 排队时间 + 人均 + 餐厅地址
- 点单技巧 + 用餐礼仪 + 文化禁忌
- 中外菜系速查(中国 8 大 + 国外 20+)
- 过敏源 / 食物中毒 / 退订 / 投诉应急

---

## 🎨 效果预览(成都 4 天 3 夜 美食之旅)

封面 + Day 2 早(钟水饺):

| 封面 | Day 2 早(钟水饺)|
|---|---|
| ![](examples/output/01_cover.png) | ![](examples/output/03_day2.png) |

完整 11 张餐 + 应急 + 必备 见 `examples/output/`

---

## 🛠 仓库结构

```
food-traveler-skill/
├── SKILL.md                       触发语 / 工作流 / 数据结构
├── README.md                      本文件
├── INSTALL.md                     装到 ~/.codex/skills/
├── LICENSE                        MIT
├── .gitignore
├── references/
│   ├── food-categories.md        ★ 8 大菜系 + 全球 cuisine 速查
│   ├── restaurant-qa.md          ★ 餐厅/点单/排队 7 大类 38 问
│   ├── food-etiquette.md         ★ 各国用餐礼仪 + 禁忌
│   ├── style-prompts.md           玻璃拟态 prompt 模板
│   └── output-formats.md          5 种手机友好输出形式
├── scripts/
│   ├── render_trip.py            ★ 统一调度器
│   ├── render_story.py           玻璃拟态 3:4 多页
│   ├── render_elder.py           老人大字版
│   ├── render_mobile.py          单张长截图
│   ├── render_food_adapter.py    ★ 美食 JSON → trip 适配器
│   └── make_ics.py               .ics 日历
├── examples/
│   ├── chengdu-food-4d3n.json    ★ 成都 4 天 3 夜 11 餐
│   └── output/                    14 张实样
└── screenshots/                   预留
```

---

## 🆚 与 trip-planner 区别

| 维度 | trip-planner | food-traveler |
|---|---|---|
| 行程主轴 | 景点 / 交通 | 餐厅 / 菜单 |
| 颗粒度 | 时间段(09:00 出发) | 餐段(早 / 午 / 下午茶 / 晚 / 宵夜) |
| 核心数据 | 景点 / 门票 | 餐厅 / 推荐菜 / 评分 |
| 提示重点 | 路线 / 排队 | 排队 / 点单 / 礼仪 |
| 应急关注 | 医疗 / 报警 | 食物中毒 / 过敏 / 退订 |

**共用**: 5 个 scripts(同 trip-planner,自动复用)

---

## 🚀 一键使用

```bash
# 用调度器(自动选 mode)
python3 scripts/render_trip.py examples/chengdu-food-4d3n.json out/ \
  --prompt "做个成都美食之旅,给爸妈看"
# → 自动 elder 版

# 显式
python3 scripts/render_trip.py examples/chengdu-food-4d3n.json out/ --mode story
python3 scripts/render_trip.py examples/chengdu-food-4d3n.json out/ --mode long

# 美食 JSON → trip-planner 格式适配(用 AI 渲染时)
python3 scripts/render_food_adapter.py food.json trip.json
```

---

## 🆕 美食 JSON 结构(核心)

```json
{
  "cover": { "title": "成都 4天3夜", "subtitle": "美食之旅", ... },
  "pages": [
    {
      "meal": "dinner",              // breakfast/lunch/snack/dinner/supper
      "time": "19:30",
      "title": "Day 1 晚",
      "cuisine": "川式火锅",
      "place": "小龙坎火锅(春熙路总店)",
      "address": "成都市锦江区...",
      "price_per_person": "¥ 120-180",
      "queue_time": "工作日 30-60min,周末 2h+",
      "rating": "4.6/5(大众点评)",
      "signature_dishes": ["牛油红锅锅底", "鲜毛肚 7上8下", "鸭血", "黄喉", "嫩牛肉"],
      "tips": ["鲜毛肚涮 7-8 秒即可,过老就嚼不动", ...]
    }
  ]
}
```

---

## 🎯 推荐 12 大美食主题路线

| 主题 | 推荐地 | 5 天预算 |
|---|---|---|
| 辣到流泪 | 成都/重庆 | ¥ 1,500 |
| 粤式早茶 | 广州/顺德/香港 | ¥ 2,500 |
| 海鲜盛宴 | 青岛/舟山/三亚 | ¥ 2,000 |
| 米其林摘星 | 上海/东京/巴黎 | ¥ 8,000+ |
| 面食控 | 兰州/西安/山西 | ¥ 800 |
| 火锅 | 重庆/成都/北京 | ¥ 1,800 |
| 烧烤 | 齐齐哈尔/锦州/延边 | ¥ 1,200 |
| 素食 | 杭州灵隐/成都文殊院 | ¥ 1,000 |
| 东南亚美食 | 曼谷/胡志明/槟城 | RM 1,500 |
| 日料朝圣 | 东京/大阪/京都 | ¥ 5,000+ |
| 地中海 | 巴塞罗那/雅典 | € 200/天 |
| 街头小吃 | 曼谷/台北/大阪 | ¥ 600 |

---

## 📜 License

[MIT](LICENSE) © 2026 food-traveler contributors
