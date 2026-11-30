---
name: jintai-anim-video-crew
description: 做动画做视频 5 步工作组总控技能（提炼自 YouTube UXpnm4ty8Rg 08:54-11:33）。指导用户与 AI 按「1想清楚(/grill-me+/plan) → 2给规矩(gemini-frontend-design+参考片拆风格圣经+GOAL_CRITERIA) → 3拆开干(大活四并行/小活单Orchestrator) → 4自己查(/browser+/goal+逐帧+分离音轨实听) → 5改到满意(红圈截图+/learn+/btw)」闭环制作高质量动画与演示视频，并严守模型额度与远端算力红线。
---

# 做动画做视频 5 步工作组（`jintai-anim-video-crew`）

本技能将视频《骂了它两个月，反重力真香了？》（[`UXpnm4ty8Rg`](https://www.youtube.com/watch?v=UXpnm4ty8Rg) `08:54–11:33`）的实战工作法，与代码动画、实录及远端音画生成能力深度融合为可执行的 1+4 协作体系。

> **事实澄清（反迎合前置）**：原片 `08:54–11:33` 讲的不是“一堆第三方做视频 MCP”，而是 **Antigravity 原生 5 步方法论 + 谷歌演示工作室 4 角色分工 + `gemini-frontend-design` 防 PPT 规矩**（其中仅在 `10:24` 浏览器自查时用到 `chrome-devtools` MCP，以及 `8:30` 提到可迁移既有 MCP/Skill）。

## 前置深潜校准（Deeper, Not Bigger）

1. **专家未言明的深层动作**：先用交互问答锁死镜头与验收边界、从参考片抽取可执行视觉参数而非“高级一点”空话、渲染后反向抽帧与分离音轨盲审。
2. **最原始一手材料**：`01_需求与计划/GRILL_ANSWERS.json`、真实参考视频抽帧与 `STYLE_BIBLE.md`、网页渲染真实截图、成片 `ffprobe` 原始流信息及反向提取的分离音轨文件。
3. **专业工具链**：`scripts/av_crew_ctl.py`、`gemini-frontend-design`、`hyperframes` / `remotion-best-practices` / `openmontage` / `rea-video` / `breeze-tts` / `ace-step` / `browser` 子代理（或 `chrome-devtools` MCP）/`ffprobe`、`ffmpeg`。
4. **外部客观判据**：`av_crew_ctl.py verify` 退出码 `0`（`GOAL_CRITERIA.json` + `ffprobe` 参数闭合）、`browser` 截图零重叠零溢字、`av-05` 只读盲审 `read_file` 眼看抽帧+耳听音轨输出 `PASS (>= 9.0/10.0)`。

## 1+4 成员分工与权限隔离

| 代号 | 角色 | 对应原片/谷歌原型 | 核心产出 | 权限 |
| :--- | :--- | :--- | :--- | :--- |
| `av-01-director-orchestrator` | 01 总控导演与调度官 | Orchestrator / 主控 | `GRILL_ANSWERS.json`、`PLAN.md`、双轨派单、`/learn` 沉淀 | 读写 |
| `av-02-storyboard-style-agent` | 02 分镜编剧与风格圣经官 | `@narrative-director` / 分镜 | `STYLE_BIBLE.md`、`GOAL_CRITERIA.json`、`SCRIPT.md`、`STORYBOARD.json` | 读写 |
| `av-03-visual-motion-builder` | 03 画面动效与录屏施工官 | `@surface-driver` / 画面 | 代码动画/实录片段/远端渲染无声画面轨 | 读写 |
| `av-04-voice-audio-master` | 04 配音配乐与母带工程官 | `@voice-sound-eng` / 配乐 | 远端配音 + 整轨BGM + `-14.0 LUFS` 混音 + 分离核验音轨 | 读写 |
| `av-05-browser-frame-qa` | 05 浏览器自查与逐帧验收官 | `@qa-review-swarm` / 验收 | `/browser` 截图核验、`verify` 检查、`read_file` 看帧听音打分 | **纯只读** |

## 5 步标准执行流程

### 第 1 步 · 想清楚（`/grill-me` + `/plan`）
- 新项目先初始化工作区：
  ```bash
  python scripts/av_crew_ctl.py init --project "<项目名>" --dir "./projects/<项目名>" --mode code-anim
  ```
- 用 `ask_question` 一次问清关键约束（片长、帧率、分辨率、视觉路线、镜头数、配音/配乐），每题推荐项放第一位并标 `(Recommended)`；确认后输出 `PLAN.md`。

### 第 2 步 · 给规矩（防 PPT + 风格圣经 + 硬标准）
- 凡涉及 Web/HTML/Canvas/动效卡片界面，先加载 `gemini-frontend-design` 防止做出廉价 PPT 感。
- 若用户提供参考视频，先拆解出具体色彩、字号、字体、运镜缓动、转场节奏，落盘 `02_规矩与风格圣经/STYLE_BIBLE.md`。
- 填写 `02_规矩与风格圣经/GOAL_CRITERIA.json`，将 `target_fps`、`target_duration_sec`、`target_width`、`target_height`、`target_lufs` 锁死。

### 第 3 步 · 拆开干（大活四并行 vs 小活单核）
- **小活/单镜/微调**：由 `av-01` 单核直接完成，**严禁为小活开 `/swarm`**。
- **大活/多轨正片**：并行调度 `av-02`、`av-03`、`av-04`，最后交由 `av-05` 门禁验收（默认用 `invoke_subagent` 调度；仅当用户主动输入 `/swarm` 时使用原生 `/swarm` 看板）。

### 第 4 步 · 自己查（`/browser` + `/goal` + 逐帧 + 分离音轨实听）
- 对所有 Web/HTML/视频预览页，必须调用 `browser` 子代理（如已装 `chrome-devtools` MCP 可辅以等待与 DOM/溢出脚本检查）逐镜截图，验证无文字重叠、无出框截断、无横向滚动条。
- 运行客观门禁脚本：
  ```bash
  python scripts/av_crew_ctl.py verify --dir "./projects/<项目名>" --video "<成片.mp4>"
  ```
- 将成片抽帧（至 `04_自查与门禁/qa_frames/`）及最终分离音轨（`04_自查与门禁/final_audio_extracted.mp3`）交由只读 `av-05` 通过 `read_file` **实看画面 + 实听音轨**。
- 用户本人复核时，推荐在 Antigravity 内置全屏查看器按住 `空格` 2× 速浏览，发现卡顿按 `,` / `.` 逐帧前后检查，并在侧栏直接试听 ≤200MB 音视频。

### 第 5 步 · 改到满意与额度护栏（红圈截图 + `/learn` + `/btw`）
- 局部不满直接截图圈出问题区域反馈给 `av-01`/`av-03`，不整片重写。
- 同一类审美或格式纠偏出现第二遍时，立即调用 `/learn`（并记入 `05_修改与沉淀/LEARNED_RULES.md`）固化为永久规矩。
- 长任务中需要了解进度，使用 `/btw` 侧栏询问，不打断主线生成。
- **模型额度纪律**：日常首选 **Gemini 4 Neon (High)**；只有攻克最难问题才上 **Carbon**；开启 `/swarm` 前检查余量，若成员因额度耗尽暂停，额度刷新后必须发一条消息唤醒才会继续。
