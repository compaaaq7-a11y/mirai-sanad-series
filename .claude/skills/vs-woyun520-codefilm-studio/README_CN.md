<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/brand/logo-mark-reverse.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/brand/logo-mark.svg">
  <img alt="codefilm-studio" src="./assets/brand/logo-mark.svg" width="80" height="80">
</picture>

# codefilm-studio

**1 个总控 Agent Skill · 33 套纯代码 WebGL2 / Canvas 商业宣传片风格包**

[English](README.md) | **中文**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-d97757)](SKILL.md)
[![Codex](https://img.shields.io/badge/Codex-skill-10a37f)](SKILL.md)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4)](SKILL.md)

<img src="./assets/readme/cover.webp" width="100%" alt="codefilm-studio 12 风格预览">

</div>

输入产品介绍或 GitHub 仓库，纯本地代码直出 **1080p @ 60fps** 商业宣传片（HTML5 Canvas + WebGL2 + 同调性程序化音效）。**零 AI 视频积分、零 Blender、零 Remotion。**

![工作流](assets/readme/workflow.webp)

## 安装

```bash
npx skills add WoYun520/codefilm-studio
```

<details>
<summary>手动安装（Claude Code / Codex / Antigravity）</summary>

```bash
git clone https://github.com/WoYun520/codefilm-studio.git && cd codefilm-studio
ln -s "$(pwd)" ~/.claude/skills/codefilm-studio        # Claude Code
ln -s "$(pwd)" ~/.codex/skills/codefilm-studio         # Codex
ln -s "$(pwd)" ~/.gemini/config/skills/codefilm-studio # Antigravity
```

</details>

## 使用

| 你只要说 | 效果 |
|---|---|
| `用 codefilm-studio 给我的产品做一支发布片` | 自动匹配风格、对齐节拍并渲染双母带 1080p60 MP4 |
| `用 08-editorial-teal-search 拍我们的 AI 研究产品` | 按需加载深青编辑部引用风格包（零冗余上下文） |
| `把 03-monochrome-3d-dof 和 25-amber-quant-terminal 混搭` | 自由组合 3D 浅景深散景与实时 K 线交易台 |
| `把我的仓库用 09-repo-showcase-grid 做成宣传片 + 六宫格` | 抓取仓库真实素材，输出 30 秒宣传片与 README 动图 |

## 风格库（33 套）

下方全部截取自本地真实 1080p60 代码渲染成片。

<table>
<tr>
<td align="center" width="50%"><b>08 · 深青编辑部引用</b><br><img src="./assets/readme/examples/saas-search.webp" width="100%" alt="08-editorial-teal-search"><br><sub><code>08-editorial-teal-search</code> · 行内引用溯源抽屉与抛物线转场</sub></td>
<td align="center" width="50%"><b>07 · 弹性自动变焦录屏</b><br><img src="./assets/readme/examples/saas-zoom.webp" width="100%" alt="07-elastic-zoom-demo"><br><sub><code>07-elastic-zoom-demo</code> · 3D 弹性自动变焦与贝塞尔丝滑光标</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>06 · AI IDE 代码流 Diff</b><br><img src="./assets/readme/examples/dev-codeflow.webp" width="100%" alt="06-codeflow-diff-ide"><br><sub><code>06-codeflow-diff-ide</code> · 多文件统一 Diff 与并行 Agent</sub></td>
<td align="center" width="50%"><b>03 · 黑白 3D 浅景深</b><br><img src="./assets/readme/examples/dev-dof.webp" width="100%" alt="03-monochrome-3d-dof"><br><sub><code>03-monochrome-3d-dof</code> · WebGL2 3D 平面投影与物理散景</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>19 · 1-Bit 手摇柄掌机</b><br><img src="./assets/readme/examples/hw-crank.webp" width="100%" alt="19-crank-1bit-handheld"><br><sub><code>19-crank-1bit-handheld</code> · 360° 折叠手摇柄与 400×240 1-Bit 反射屏</sub></td>
<td align="center" width="50%"><b>18 · 液态玻璃光学折射</b><br><img src="./assets/readme/examples/hw-glass.webp" width="100%" alt="18-liquid-glass-optics"><br><sub><code>18-liquid-glass-optics</code> · 实时 GLSL 2.5D SDF 折射与色散焦散</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>25 · 琥珀量化交易终端</b><br><img src="./assets/readme/examples/fin-terminal.webp" width="100%" alt="25-amber-quant-terminal"><br><sub><code>25-amber-quant-terminal</code> · <code>&lt;GO&gt;</code> 键盘、纵轴突破重缩放与盘口深度</sub></td>
<td align="center" width="50%"><b>24 · 机械翻牌金融科技</b><br><img src="./assets/readme/examples/fin-splitflap.webp" width="100%" alt="24-splitflap-fintech-board"><br><sub><code>24-splitflap-fintech-board</code> · 3D 铰链 Solari 翻牌墙与拉丝黑钛卡</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>11 · 情感水彩光点</b><br><img src="./assets/readme/examples/brand-watercolor.webp" width="100%" alt="11-emotive-watercolor-point"><br><sub><code>11-emotive-watercolor-point</code> · 日光水彩着色器与 1,400 点像素雕塑</sub></td>
<td align="center" width="50%"><b>27 · 3D 厚底糖果游戏化</b><br><img src="./assets/readme/examples/pop-candy.webp" width="100%" alt="27-gamified-candy-3d"><br><sub><code>27-gamified-candy-3d</code> · 零模糊 3D 厚底按钮与连胜礼花</sub></td>
</tr>
</table>

<details>
<summary><b>查看全部 33 套风格包（5 大分类）</b></summary>

- **SaaS 与开发者（01–09）**：[`01-kinetic-rsvp-launch`](styles/01-kinetic-rsvp-launch/style.md) · [`02-macro-ui-shader`](styles/02-macro-ui-shader/style.md) · [`03-monochrome-3d-dof`](styles/03-monochrome-3d-dof/style.md) · [`04-3d-command-palette`](styles/04-3d-command-palette/style.md) · [`05-prism-edge-network`](styles/05-prism-edge-network/style.md) · [`06-codeflow-diff-ide`](styles/06-codeflow-diff-ide/style.md) · [`07-elastic-zoom-demo`](styles/07-elastic-zoom-demo/style.md) · [`08-editorial-teal-search`](styles/08-editorial-teal-search/style.md) · [`09-repo-showcase-grid`](styles/09-repo-showcase-grid/style.md)
- **品牌与编辑部（10–17）**：[`10-parchment-serif-editorial`](styles/10-parchment-serif-editorial/style.md) · [`11-emotive-watercolor-point`](styles/11-emotive-watercolor-point/style.md) · [`12-monochrome-ink-blocks`](styles/12-monochrome-ink-blocks/style.md) · [`13-multiplayer-vector-canvas`](styles/13-multiplayer-vector-canvas/style.md) · [`14-swiss-bauhaus-poster`](styles/14-swiss-bauhaus-poster/style.md) · [`15-tactile-gouache-motion`](styles/15-tactile-gouache-motion/style.md) · [`16-editorial-data-explainer`](styles/16-editorial-data-explainer/style.md) · [`17-cinemascope-35mm-trailer`](styles/17-cinemascope-35mm-trailer/style.md)
- **硬件与光学（18–22）**：[`18-liquid-glass-optics`](styles/18-liquid-glass-optics/style.md) · [`19-crank-1bit-handheld`](styles/19-crank-1bit-handheld/style.md) · [`20-glyph-dot-matrix`](styles/20-glyph-dot-matrix/style.md) · [`21-industrial-spec-manual`](styles/21-industrial-spec-manual/style.md) · [`22-optical-lens-monograph`](styles/22-optical-lens-monograph/style.md)
- **金融与态势（23–26）**：[`23-luminous-mesh-fintech`](styles/23-luminous-mesh-fintech/style.md) · [`24-splitflap-fintech-board`](styles/24-splitflap-fintech-board/style.md) · [`25-amber-quant-terminal`](styles/25-amber-quant-terminal/style.md) · [`26-tactical-contour-sandtable`](styles/26-tactical-contour-sandtable/style.md)
- **消费与实验（27–33）**：[`27-gamified-candy-3d`](styles/27-gamified-candy-3d/style.md) · [`28-dopamine-wrapped-data`](styles/28-dopamine-wrapped-data/style.md) · [`29-elastic-pastel-browser`](styles/29-elastic-pastel-browser/style.md) · [`30-cosmos-starfield-chronicle`](styles/30-cosmos-starfield-chronicle/style.md) · [`31-phosphor-crt-arcade`](styles/31-phosphor-crt-arcade/style.md) · [`32-high-contrast-mincho-teaser`](styles/32-high-contrast-mincho-teaser/style.md) · [`33-inflatable-ceramic-3d`](styles/33-inflatable-ceramic-3d/style.md)

</details>

## 音频方案（原生支持 Gemini Lyria · 本地音乐 · 离线合成）

| 模式 | 说明 |
|---|---|
| **Gemini API · Lyria（推荐 AI 配乐）** | 只需 `GEMINI_API_KEY` — [`scripts/gemini_bgm.py`](scripts/gemini_bgm.py) 内置全部 32 套风格映射，支持 `lyria-realtime-exp` 精确锁死 BPM + 调性直出 48kHz WAV，或 Lyria 3（`clip` / `pro`）完整编曲 |
| **任意本地音乐** | 扔入任意 `.mp3` / `.wav` / `.m4a` — [`scripts/beat_probe.py`](scripts/beat_probe.py) 自动测拍并让每个切镜踩点 |
| **内置离线合成器（零 Key 保底）** | 零配置 — [`scripts/synth_bgm.py`](scripts/synth_bgm.py) 用纯 NumPy 本地生成 4 段式配乐与同调性音效 |
| **Suno MCP（可选增强）** | 仅在已连接且用户同意时调用；已渲染成片也支持 `ffmpeg -c:v copy` 1 秒无损换歌 |

## 产物与依赖

- **产物**：`*_1080p60.mp4`（配乐 + 音效）、`*_bgm_only_1080p60.mp4`（纯配乐）、单文件 HTML/WebGL2 源码、Python 音效脚本与 16 帧 `qa_sheet.png`。
- **依赖**：Node.js 18+、Chrome/Chromium、Python 3.9+（`numpy`, `pillow`；如需 Gemini Lyria 配乐可另装 `google-genai>=1.52.0`）、FFmpeg。

---

[Apache-2.0 协议](LICENSE) · 风格文档中提及的品牌仅作视觉灵感参考，实际出片请使用你自己的品牌与文案。
