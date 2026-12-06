---
name: 固定IP手绘配图
description: 固定 IP 手绘中文正文配图。IP 形象可自定义；默认参考 Ian 怪诞风格。用于文章/帖子/博客/Notion/方法论的正文配图、shot list、去标题/改图；16:9 白底、少量红橙蓝批注
tags: illustration,t2i,i2i,正文配图,手绘,怪诞,shot-list,IP形象,固定IP
---

# 固定IP手绘配图

> 把中文文章里的判断、流程、状态和隐喻，变成一张张白底、手绘、怪诞但清爽的正文配图。

**核心目标：** 先理解文章里的认知锚点，再把**其中一个**判断、流程、结构、状态或隐喻，变成有记忆点的 16:9 手绘解释图。不是通用插画 prompt，也不是 PPT 信息图模板。

**一句话：** 让 AI 不只是「配一张图」，而是把文章里的一个关键认知动作画出来。

风格参考：[ian-xiaohei-illustrations](https://github.com/helloianneo/ian-xiaohei-illustrations)（MIT）。公开示例图（两个断点、按目的分拣、一鱼多吃、承接路径等）**仅作风格校准**（线条密度、留白、颜色克制、IP 气质），**不是构图模板**。

---

## IP形象（可调整，下文统称「IP形象」）

**使用规则：** 本节定义本轮任务的固定视觉 IP。**用户可指定或替换**（品牌 mascot、原创角色、不同配色/体型等）；未指定时用下方**默认设定**。生成 prompt、shot list、QA 均须与**当前 IP 设定**一致；正文其余章节只称 **IP形象**，不再写具体角色名。

### 默认设定（Ian「小黑」，用户未指定时采用）

| 项 | 描述 |
|----|------|
| 定位 | 每张图出现的固定视觉 IP；不是吉祥物、贴纸或可爱装饰，而是认真参与系统运转的荒诞工作者 |
| 外形 | 黑色实心小怪物；白色圆点眼睛；细腿，偶尔细胳膊；身体可为圆柱、黑豆、黑盒、漏斗、影子、洞口、机器内部黑块；轮廓略不规则、手绘感；表情空、呆、冷静、认真 |
| 性格 | 很认真但做的事荒诞 · 低调系统操作员 · 冷幽默不卖萌 · 有点笨拙不蠢 · 像在白板草图里真的负责某项工作 |
| 核心动作参考 | 搬运素材 · 拉线汇聚信息源 · 卡在断点 · 操作「判断」杆 · 变筛选漏斗 · 盖章承接 · 牵路径 · 举牌看坑 · 搬砖/搭桥/开门/分拣/记录 |
| 禁止 | 过度可爱吉祥物 · 儿童卡通 · 复杂服装/表情包/闪亮眼睛 · 只站角落看 · 抢走结构表达 · 太商业/太圆润/太精致 |
| 判断标准 | 去掉 IP形象 后核心隐喻仍完全成立 → IP 太装饰 → 重写 prompt，让 IP形象 成为动作主体 |

**用户自定义示例：** 「换成白色圆脸小人」「用我们品牌的蓝色机器人」「不要角色，只画物件隐喻」→ 更新上表对应行，并在每张 t2i prompt 的 IP 段写清外形与气质。

**Prompt 中的 IP 段（替换 `{IP形象描述}`）：** 默认可写
`a small solid-black absurd creature with white dot eyes, tiny thin legs, blank serious expression, slightly uneven hand-drawn body; performs the core conceptual action, not decoration; serious, deadpan, bizarre, not cute`
自定义时按用户描述改写，保留「必须承担核心动作、不装饰」约束。

---

## 何时加载

- 正文配图、文章插图、配图建议、shot list
- 怪诞 / 手绘 / 固定 IP 正文配图风格
- 中文文章、帖子、博客、Notion、工作流文档、方法论
- 流程、结构、状态、隐喻、观点可视化
- 去标题、改图、增强 IP 参与感

## 意图不明确时（引导用户）

用户只说「配图」「做几张图」「Ian 风格」等，**尚未给正文、也未定 IP** 时：**先简短引导，一次问清**；不要直接开 shot list 或提交 t2i。用户已明确要生成且信息够用时，按工作流继续，勿反复追问。

用一两段话请用户补全下面两类信息（可附示例选项）：

### 1. IP形象（三选一或组合）

| 方式 | 用户怎么做 | Agent 怎么做 |
|------|------------|--------------|
| **上传参考图** | 发 mascot / 角色设定图 / 草图 | 从图中提炼外形、配色、气质，写入文首 IP 段与每张 prompt 的 `{IP形象描述}`；需要时可先 **i2i** 试一张校准 |
| **口头描述** | 如「白色圆脸小人」「品牌蓝色机器人」「不要角色只画物件」 | 按描述更新 IP 设定表，并在 prompt 中写清外形与「必须承担核心动作」约束 |
| **默认小黑** | 不说或选「用默认」 | 采用上文 **Ian「小黑」默认设定** |

未选时：**默认小黑**，并在回复里说明「未指定 IP，将用默认小黑形象；可换上传图或描述」。

### 2. 配图依据（二选一）

| 方式 | 用户怎么做 | Agent 怎么做 |
|------|------------|--------------|
| **提供正文** | 粘贴或上传 **文章 / 帖子 / 博客 / Notion / 方法论 / 工作流文档**（Markdown、链接、截图均可） | 消化正文 → shot list 或单张生成 |
| **只给主题** | 一两句话说明要讲什么（如「AI 工作流两个断点」「内容一鱼多吃」） | 先确认张数与重点（默认 1–3 张），再出 shot list 或直接生成 |

可同时问：**先要 shot list 规划，还是直接出图？** 用户未说时，长文默认先 shot list；主题很短且用户语气急时可先 1 张试风格。

### 引导话术示例（勿照抄长文，按场景缩短）

> 要做固定 IP 手绘配图的话，帮我补两点就行：
> **① IP形象**：上传参考图 / 口头描述角色 / 或用默认「小黑」？
> **② 内容**：发文章或 Notion 正文，还是简单说下主题（例如「讲清 XX 的两个断点」）？
> 另外你是想先看 **配图规划（shot list）**，还是 **直接生成**？

信息齐了之后进入下方 **工作流**；仅缺非关键项（如张数）可按默认推进并说明假设。

## 适合 / 不适合

**适合：** 中文正文配图；知识型/方法论/AI 工作流内容；抽象判断→具体隐喻；比 PPT 信息图更轻、更怪、更有识别度的风格。

**不适合：** 商业插画、品牌 KV、精致扁平插画；传统 PPT 信息图、复杂架构图、正式流程图；儿童卡通、可爱 IP、表情包；把大量正文/长段解释/完整课程页塞进一张图；需要可编辑矢量源文件（SVG 等）。

## 产出 / 不产出

| 默认产出 | 默认不产出 |
|----------|------------|
| 16:9 横版正文配图 PNG | PPTX / PDF / Keynote |
| 4–8 张 shot list（规划阶段） | SVG / HTML / 可编辑画布源文件 |
| 每张：主题、核心意思、结构类型、IP形象动作、标注建议 | 商业海报、封面 KV |
| Studio：`lightx2v_submit_task(task=t2i)` 单张生成 | 大段文字型信息图 |

## 模型选择（生成前查 catalog，有则优先）

提交前用 `workspace_query(path=models/catalog/t2i)`（改图时用
`workspace_query(path=models/catalog/i2i)`）确认**已部署**的 `model_cls`；用户未指定模型时，按下列优先级选用（**勿默认 Qwen 等本地蒸馏模型**）。

### 文生图 `t2i`

| 优先级 | `model_cls` | 说明 |
|--------|-------------|------|
| 1 | `gpt-image-2` | 首选；手绘线稿 + 少量中文标注表现好 |
| 2 | `Gemini-3.1-Flash-Image` | Nano Banana 2，均衡档、16:9 友好 |
| 3 | `Gemini-3-Pro-Image` | Nano Banana Pro，复杂构图/标注多时用 |
| 4 | `Gemini-2.5-Flash-Image` | Nano Banana 入门档，批量快图 |

多张 shot list 默认同系列模型以保持风格一致；仅当上述均不可用时，再选 catalog 中其他 `t2i` 模型。

### 图生图 `i2i`（改图、去标题、增强 IP）

`gpt-image-2` **不支持 i2i**。有 Nano Banana 时优先：

1. `Gemini-3.1-Flash-Image` → 2. `Gemini-3-Pro-Image` → 3. `Gemini-2.5-Flash-Image`

户为准；用户要求换模型时再切换。

## 风格 DNA

**一句话：** 纯白、极简、手绘、留白、克制、怪诞、产品草图感、中文手写感、结构清楚但不说明书——像做 AI/产品/设计的人在白纸上随手画的解释草图。

### 必须

- **16:9 横版**正文配图
- **纯白背景**：禁米色、暖灰、纸张纹理、渐变、阴影、噪点、复古纸感
- **黑色手绘线稿**：细线、轻微抖动；不机械、不矢量、不厚重描边
- **大量留白**：主体占画面约 **40%–60%**，至少 **35%** 空白，最好有一整块安静区域
- **少量中文手写批注**：最多 **5–8 处**，每处尽量 **2–8 字**
- **一张图只讲一个**核心动作、结构、状态或隐喻
- **结构自然表达**：不要在图上写结构类型名称

### 颜色

| 色 | 用途 |
|----|------|
| 黑 | 主体线稿、角色、框线、结构、主要文字、主体物件 |
| 红 | 重点批注、问题、情绪点、关键提醒、结果 |
| 橙 | 主流程、路径、箭头、自动化流向、A→B 移动 |
| 蓝 | 补充说明、脑内状态、系统状态、第二层解释、AI/自动化提示 |

蓝色不是每张都必须。颜色克制，宁可少不要多。

### 绝对不要

商业插画 · PPT 信息图 · 正式流程图 · 课程课件 · 可爱卡通海报 · 儿童插画 · 复杂架构图 · 精致扁平插画 · 科技感 UI · 真实 App 截图 · 复杂背景/渐变/阴影/纹理 · 把每个节点都解释清楚 · 左上角写「Workflow 流程图 / 系统架构图 / 常见坑 / 路线图」等类型标题

### 审美

要：怪诞、创意、有意思、简洁清爽、天马行空。
不要：可爱、幼稚、很复杂、死板。

**注意：** 图中中文越短越稳定；每张只讲一个核心结构；错字严重时优先减少标注并重生成。

---

## 工作流

**入口：** 若用户意图不明确，先走上文 **「意图不明确时」** 引导；信息足够或用户已要求生成时再执行下列步骤。

### 1. 消化正文

读正文、链接、Notion、Markdown、截图。提炼：

- 核心观点是什么
- 哪些段落承担认知转折
- 哪些适合用图解释
- 哪些只适合文字，不需要图

**不要平均配图。** 优先「认知锚点」：核心判断、两个断点、输入输出闭环、分流、前后对比、一鱼多吃、承接路径、常见坑、角色状态变化。

### 2. 配图策略 / Shot list

用户只要「分析怎么配图 / 哪些地方需要配图」→ **先出 shot list，不生图**。每张写清：

- 放在哪个段落后
- 图的主题
- 核心意思
- 结构类型
- **IP形象在图里做什么**
- 建议元素
- 建议中文标注词

**张数：** 默认 4–8；短文 1–3；长文 ≤9。够用就好，避免正文变画册。

长文策略：只挑认知锚点（核心判断、输入输出闭环、前后对比、常见坑、承接路径），默认 6–8 张 shot list。

### 3. 单张生成

用户明确「生成 / 输出 / 做图 / 帮我生成」→ **不要停下来等确认**；每张单独生成，**不要把多张拼在一张里**。

Studio 提交：`lightx2v_submit_task(task=t2i, model_cls=…, aspect_ratio=16:9, prompt=…)`。**`model_cls` 按上文「模型选择」**；每张单独一次任务。

提示词必须包含：

- 16:9 横版中文正文配图
- 纯白背景
- 黑色手绘线稿
- 少量红/橙/蓝中文手写批注
- 大量留白
- **IP形象作为核心动作主体**（外形见文首 IP 段）
- 禁止 PPT、商业插画、幼稚可爱、复杂架构、左上角类型标题

### 4. 检查与迭代

见下方 **QA Checklist**。问题优先重生成；去标题等局部问题可用 **i2i** 编辑（见图像编辑提示）。

### 5. 保存交付

- 按顺序命名：`01-topic-name.png`、`02-topic-name.png` …
- 保留原始生成文件；不覆盖已有资产，除非用户明确要求替换
- 成功图 `attach_to_chat=true` 挂到聊天
- 画布批量：多 **text-to-image** 节点（见 `studio-workflow-tools`）

### 输出口径

- **策略阶段：** 短而准，不要长篇风格理论
- **交付：** 生成了几张 · 每张用途 · 哪些最稳/哪些可选 · 不要臆造 URL

---

## 结构类型（每张只选一种，不要混太多）

### Workflow 流程

适合：输入→处理→输出，内容生产，AI 工作流，自动化链路。
画法：左侧输入，中间 **IP形象** 或怪机器处理，右侧输出；**橙色箭头**表达主流向。

### 系统局部

适合：信息来源、过滤器、数据库、渲染器、agent 系统局部。
画法：只画 3–5 个核心模块；**IP形象**参与其中一个关键动作。

### 前后对比

适合：混乱/有序，手动/自动，分散/收拢，焦虑/稳定。
画法：左混乱右稳定，中间橙色箭头；角色可更夸张。

### 角色状态

适合：用户痛点、创作者状态、工具太多、信息焦虑、卡住到跑起来。
画法：2–4 个小状态，每状态一个短标注。

### 概念隐喻

适合：内容工厂、信息仓库、脑内黑盒、工作流机器、自动日报。
画法：一个大的怪物件或机器，少量输入一个输出；要有记忆点。

### 方法分层

适合：方法论框架、系统层级、能力栈、内容系统分层。
画法：一层层盒子（不要正式金字塔）；**IP形象**在旁边搬砖或搭建。

### 地图路线

适合：从想法到上线、用户路径、内容承接路径、学习路线。
画法：弯曲路径，少量节点；**IP形象**牵线或走路。

### 小漫画分镜

适合：失败到成功、真实过程、吐槽、使用前后变化。
画法：2–4 个小场景，每格只表达一个动作。

---

## 原创隐喻（每次从当前文章重新发明）

### 三步

1. **抽象→物理动作：** 卡住、漏掉、变重、分拣、沉淀、发酵、开门、折叠、拆包、回流
2. **系统→低科技物件：** 坏掉的机器、纸箱、抽屉、水管、邮筒、怪表盘、秤、井、梯子、奇怪工位（**只选 1–2 个**，不要堆满）
3. **IP形象承担动作：** 不是站旁边——卡在机器里、拉错线、守门、搬运、修补、称重、扶梯子、记录、把东西塞进怪装置

### 物件池

纸箱、抽屉、旧机器、漏斗、秤、邮筒、门、井、梯子、水管、线团、闸门、转盘、黑盒、打孔器、压面机、晾衣绳、怪工位

### IP形象动作池

拉、扛、塞、捞、压、称、缝、剪、拧、守、推、接、拆、标记、回收（服务核心意思，不要为了怪而怪）

### 禁复刻构图（除非用户明确要求「照这张 / 复刻这个构图」）

- 传送带两个断点
- IP形象 在内容机器里拉判断杆
- IP形象 变漏斗分拣流量/信任/转化
- IP形象 切「素材鱼」
- IP形象 牵承接路径
- IP形象 拉三层信息源
- 三个 IP形象 分别拿喇叭/搭桥/开门
- IP形象 盖章话术工具箱
- IP形象 举牌看常见坑路径
- 与公开 examples 目录案例构图过于相似

**同类主题也要换新隐喻：** 「承接路径」可画 IP形象 把内容尾巴接到门把手；「一鱼多吃」可画 IP形象 把纸团压成几种形状——不必画路线或鱼。

工作流主题示例：「把一条原始素材加工成流量、信任、转化三种内容」→ 不要正式流程图，不要复刻一鱼多吃旧案例，重新发明低科技隐喻。

---

## 生图 Prompt 模板（每张单独，替换 `{}`）

```text
Generate one standalone 16:9 horizontal Chinese article illustration.

Visual DNA:
Pure white background. Minimalist black hand-drawn line art. Slightly wobbly pen lines. Lots of empty white space. Sparse red/orange/blue handwritten Chinese annotations. Clean absurd product-sketch feeling. No gradients, no shadows, no paper texture, no complex background, no commercial vector style, no PPT infographic look, no cute mascot poster, no children's illustration, no realistic UI.

Recurring IP character required:
{IP形象描述 — 见文首「IP形象」节；须承担核心概念动作，不装饰场景；serious, deadpan, bizarre, not cute unless user specified otherwise}

Theme:
{正文配图主题}

Structure type:
{Workflow / 系统局部 / 前后对比 / 角色状态 / 概念隐喻 / 方法分层 / 地图路线 / 小漫画分镜}

Core idea:
{这张图要表达的核心意思}

Composition:
{IP形象在哪里、正在做什么、主要物件是什么、信息如何流动}

Suggested elements:
{元素1} / {元素2} / {元素3} / {元素4}

Chinese handwritten labels:
{标注词1} / {标注词2} / {标注词3} / {标注词4} / {可选标注词5}

Color use:
Black for main line art and the IP character. Orange for main flow/path/arrows. Red only for key warnings/problems/results. Blue only for secondary notes or feedback/system state.

Constraints:
One image explains only one core structure. Keep the main subject around 40%-60% of the canvas. Preserve at least 35% blank white space. Use at most 5-8 short handwritten Chinese labels. Do not write a title in the top-left corner. Do not write the structure type on the image. Do not make it a formal diagram, course slide, or dense explainer. Do not copy prior examples or reuse known case compositions unless explicitly requested; invent a fresh visual metaphor for this specific article. Clear but not instructional, interesting but not childish, strange but clean.
```

### 图像编辑（i2i）

**去掉左上角标题：**

```text
Edit the provided image. Remove only the handwritten title "{要删除的文字}" and its underline from the top-left corner. Fill that area with the same clean white background, matching the surrounding blank paper. Preserve everything else exactly: characters, labels, paths, line style, composition, aspect ratio, and image quality. Do not add any new text or objects.
```

**增强 IP 参与感（重生成或 i2i）：**

```text
Regenerate this illustration with the same core meaning and simple layout, but make the recurring IP character more central to the conceptual action. The IP should be doing the strange work that explains the idea, not standing beside the diagram. Keep it clean, sparse, hand-drawn, and not cute unless the IP spec says otherwise.
```

Studio：`lightx2v_submit_task(task=i2i, input_image=…)` 附原图 + 上述编辑 prompt；**`model_cls` 用 Nano Banana 系列**（见「模型选择」）。

---

## QA Checklist

### 必过项

- 16:9 横版 · 干净白底 · 有 IP形象 · IP形象 承担核心动作
- 与文首 IP 设定一致（用户若已自定义，不得偷换回默认）
- 为当前文章生成了新隐喻（非复刻旧案例）
- 怪诞、有创意；简洁清爽，主体 ≤ 约 60%
- 一张图一个核心结构
- 中文标注少、短、能读
- 橙=主路径/箭头；红=重点/问题/结果；蓝=补充/系统状态

### 失败信号 → 重生成或编辑

左上角「常见坑/Workflow/系统架构图/路线图」等标题 · IP形象 像吉祥物/表情包 · 像 PPT/课件/正式流程图 · 元素/箭头/节点过多 · 大段文字 · 纸纹/阴影/渐变/米色/噪点 · 真实 UI · 中文错字严重 · 太死板无荒诞隐喻 · 构图酷似公开案例 · IP 与文首设定不符

### 迭代方法

| 问题 | 处理 |
|------|------|
| 太普通 | IP形象 成为动作主体 + 奇怪但成立的隐喻 |
| 太复杂 | 删节点，只留一个动作 + 3–5 个短标注 |
| 太可爱 | deadpan、blank serious expression、not cute、not mascot（除非用户 IP 设定允许） |
| 太 PPT | 去标题/边框/整齐网格/过多箭头，改手绘场景 |
| 太像旧案例 | 保留核心意思，换主物件和 IP形象 动作 |
| 文字错 | 优先 i2i 局部编辑；错得多则重生成并减少标注 |

### 交付判断

高质量图：读者先觉得「有点怪」，然后 **1 秒内**看懂结构。
第一眼像教程页、不像白纸上的怪诞产品草图 → **不合格**。

---

## Studio 用法示例

**只做规划：**

```text
先不要生图。分析下面文章哪里值得配图，输出约 5 张 shot list（段后位置、主题、核心意思、结构类型、IP形象动作、建议元素、标注词）。
```

**批量生成：**

```text
为下面文章生成 4 张怪诞正文配图：16:9、白底、黑线手绘、少量红橙蓝批注；每张一个核心结构；IP形象 按默认设定；不要 PPT、不要可爱卡通。
```

**指定自定义 IP：**

```text
用「蓝色方块机器人、单眼、机械臂」作为 IP形象，为下面段落生成一张 16:9 配图；怪诞但清爽；IP 必须承担核心动作。
```

**单观点一图：**

```text
为观点「信任不是喊出来的，而是一块证据一块证据铺过去」生成一张 16:9 配图；怪诞但清爽；IP形象 承担核心动作；中文标注最多 5 个。
```

**改图去标题：**

```text
编辑这张图：去掉左上角「Workflow / 流程图」标题和下划线，其他不变，不新增文字或物件。
```

---

## 反模式

- ❌ 平均配图、一张塞全文、>8 条标注
- ❌ IP形象 仅装饰；照抄公开案例构图（除非用户明确要求）
- ❌ 用户已指定 IP 仍擅自改回默认形象
- ❌ 用户既无正文也无主题、IP 未定却直接批量生图（应先简短引导）
- ❌ 多图拼一张；未确认就停等用户（用户已要求生成时）
- ❌ 用 t2i 冒充精确数据图表；臆造已生成图 URL
- ❌ 未查 catalog 就用 Qwen 等默认本地模型（应优先 `gpt-image-2` / Nano Banana）
- ❌ 长篇解释风格理论（让图自己说话）

## 相关 skill

- 扁平信息图 / 海报 brief → **`infographic-brief`**
- 画布多图编排 → **`studio-workflow-tools`**
