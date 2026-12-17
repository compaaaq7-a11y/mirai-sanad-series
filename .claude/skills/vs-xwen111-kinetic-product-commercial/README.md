# 🎬 Kinetic Product Commercial Skill

> **把这套商业广告导演 SOP 喂给你的 AI Agent，替换任意产品名，即可批量产出 10 秒高定、极简、零 PPT 感的商业动效宣传片。**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-black.svg)](./SKILL.md)
[![Format](https://img.shields.io/badge/Output-1080p%2030fps%20MP4-crimson.svg)](#)

---

## ✨ 实拍级成片效果演示（同套 SOP 跨品类一键复用）

以下两条全英文商业宣传片均由同一套 Skill 导演 SOP 自动调度生成——仅替换了产品主题、四色状态机与物理动作事件，零手工剪辑：

### 1. Coca-Cola 可口可乐（10 秒 · 极寒清凉 + 先快后慢子弹时间升格）
> 亮点：漆面正红 + 冰霜弧形瓶前景穿插 + 失重气泡浪花 + 冰块砸入空水晶杯触发 1000fps 液冠升格 + 三轨实录音效混音

![Coca-Cola Kinetic Commercial Demo](./assets/demo-cocacola.gif)

### 2. Starbucks 星巴克咖啡（9.6 秒 · 极简高定 + 黄金浓缩波浪）
> 亮点：深森林翡翠绿 + 透明英雄冰咖杯 Z 轴穿插 + 暖香槟白棚失重咖啡波浪 + 曜石黑单线铜勾勒 + 官方 Siren 极简定版

![Starbucks Kinetic Commercial Demo](./assets/demo-starbucks.gif)

---

## 🧠 这套 Skill 沉淀了什么导演思维？

普通 AI 宣传片之所以容易“廉价、像 PPT、像静图硬放大”，核心是因为缺少真正的商业导演逻辑。本 Skill 将完整工作流抽象为**平台无关的标准 SOP**：

1. **反 PPT 极简铁律**：砍掉封面页、`01/` 章节角标、装饰细线、副标题墙与重复 2D 贴片；每幕最多 1 个雕塑级核心词，80% 的注意力还给产品质感与物理运动。
2. **四色状态机（高张力色彩平衡）**：
   `品牌高饱和漆面主色` → `高调纯净画廊底（配上下 22px 品牌细边条）` → `曜石极黑单线雕塑重拍` → `回归品牌主色官方 Logo 定版`。
3. **防“静图放大”的 0→1 纯动作物理链**：
   绝不用已经定格在飞溅高潮的静图去锁死视频模型运镜，而是明确拆分 `0–1.5s 疾速起势` → `1.5–3.8s 撞击瞬间子弹时间升格 + 机械臂环绕` → `3.8–5.0s 快切收尾`。
4. **真实速度曲线（Speed Ramp）**：
   用 FFmpeg 烘焙音画同步的 `2.2x–2.4x 快切 → 0.50x–0.78x 子弹时间 → 2.0x 快甩` 变速片段，并在 Remotion 中匹配同频虚拟镜头推拉惯性。
5. **高定动效与电影皮肤**：
   商业展示斜体字、逐字基线遮罩（`expoOut` 权威缓动）、斜向描边转实心扫掠、双色建筑细带左至右划像、`mix-blend-mode: multiply` 光影融合、全片统一 35mm 胶片微颗粒。
6. **广播级三轨声音混音**：
   商业高能配乐高潮段 + 视频模型原生动态音效直出 + 真实录制 CC0 Foley 音效（经 `silencedetect` 去静音精准卡帧）+ `-1.0 dB` 真峰值防削波限幅。

---

## 🚀 怎么使用这个 Skill？（喂给 Agent 就能学会）

### 前置准备（解锁全自动批量出片的关键）
本 Skill **不绑定任何单一 AIGC 平台**。为了让 Agent 自动完成「生图 → 生视频 → 配乐 → Remotion 剪辑封装」全链路：
- **推荐**：在你的 Agent 客户端（Antigravity / Claude Code / Cursor / Codex 等）中连接 **Higgsfield MCP** 或其他任意支持**图片生成 / 视频生成 / 音乐生成**的 **AIGC 平台 MCP**；
- **可选**：本地安装 `Node.js`、`FFmpeg`（用于 Remotion 渲染与速度曲线烘焙）；如需真实实录音效，可配合 Freesound 音效检索能力使用。
- 如果你暂时没接 AIGC MCP，也可以直接把现成的产品透明图和实拍视频素材丢给 Agent，让它复用本 Skill 的分镜节奏与 Remotion 高定动效包装。

---

### 方式一：最简单——直接把本仓库链接喂给你的 Agent
直接复制下面这段话发给你的 Agent（把产品名和卖点换成你自己的）：

```text
请先学习这个开源 Skill 仓库：https://github.com/xwen111/kinetic-product-commercial
（重点阅读 SKILL.md 和 references/ 目录下的全部规范）。

学会之后，请按这套 10 秒高定商业广告 SOP，帮我为【你的产品，例如：Nike 竞速跑鞋 / 迪奥真我香水 / 红牛功能饮料】制作一条全英文（或中文）商业宣传片，突出【核心卖点，例如：轻盈爆发力 / 冰爽刺激 / 高级丝滑质感】。
```

### 方式二：安装为本地全局 / 项目 Skill（适合高频批量出片）

- **通过 CLI 一键安装**：
  ```bash
  npx skills add xwen111/kinetic-product-commercial
  ```
- **或手动克隆到 Agent Skill 目录**：
  - Antigravity 全局目录：`~/.gemini/config/skills/kinetic-product-commercial`
  - 任意项目工作区目录：`.agents/skills/kinetic-product-commercial`

  ```bash
  git clone https://github.com/xwen111/kinetic-product-commercial.git ~/.gemini/config/skills/kinetic-product-commercial
  ```

安装完成后，在任意新对话中只需说：
> **“用 `kinetic-product-commercial` 帮我做一条 10 秒全英文的【产品名】广告片，突出【核心卖点】。”**

Agent 会自动检测你当前连接的 AIGC MCP，并严格按五幕导演 SOP 输出完整 `1920×1080 30fps` 成片。

---

## 📦 支持的商业品类（内置一键替换矩阵）

详见 [references/category-blueprints.md](./references/category-blueprints.md)，内置 6 大高频品类的四色方案、极简英文词与物理动作链模板：

- 🥤 **碳酸与冰镇饮品**（可乐、苏打水、气泡酒、功能饮料）
- ☕ **精品咖啡与现制茶饮**（冷萃、拿铁、抹茶、果茶）
- ✨ **高端美妆护肤与香水**（精华液、面霜、香水瓶）
- 👟 **运动鞋服与户外装备**（跑鞋、篮球鞋、冲锋衣）
- 🎧 **3C 数码与声学产品**（降噪耳机、手机、相机）
- 🍔 **美食与零食**（汉堡、巧克力、冰淇淋）

---

## 📁 仓库结构

```text
kinetic-product-commercial/
├── SKILL.md                              # 核心导演 SOP（AIGC MCP 引导、反 PPT 红线、五幕调度与质检）
├── references/
│   ├── category-blueprints.md            # 6 大品类四色状态机 / 文案 / 物理动作替换矩阵
│   ├── speed-ramp-and-audio.md           # FFmpeg 音画同步速度曲线烘焙与三轨混音母带配方
│   └── remotion-motion-recipes.md        # Remotion 高定字体、逐字遮罩、斜扫实心、划像与胶片颗粒配方
├── assets/
│   ├── demo-cocacola.gif                 # 可口可乐 10 秒高能升格版效果演示
│   └── demo-starbucks.gif                # 星巴克 9.6 秒高定极简版效果演示
├── README.md
└── LICENSE                               # MIT License
```

---

## 📄 开源协议与免责声明

- 本项目基于 **[MIT License](./LICENSE)** 开源，欢迎自由使用、修改、二次分发与用于批量电商/社媒创作。
- README 中展示的 Starbucks 与 Coca-Cola 动图仅为本 Skill 的**非官方概念创意演示（Concept Demo）**，相关商标与图形版权归原品牌方所有；实际商业投放请使用您拥有合法授权的品牌资产。
