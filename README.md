# 做动画做视频 5 步工作组（`jintai-anim-video-crew`）

> 🌐 **在线速查与启动台（20.5px 适老大字版）**：https://aikingtai-ctrl.github.io/jintai-anim-video-crew/

本工作组提炼自视频《骂了它两个月，反重力真香了？》（[`UXpnm4ty8Rg`](https://www.youtube.com/watch?v=UXpnm4ty8Rg) 第 7 章 `08:54–11:33`「做动画、做视频的几招」），并融合谷歌官方 Demo Studio 4 角色流水线与专业音画验收规范，形成 **1 名总控导演 + 4 名专业执行/验收成员** 的标准化 Antigravity 插件工作组。

## 一键安装插件

```bash
agy plugin install https://github.com/aikingtai-ctrl/jintai-anim-video-crew
```

## 核心 5 步流水线

1. **想清楚（`/grill-me` + `/plan`）**：先用结构化单选题对齐片长、画幅、风格、镜头数与配音配乐，再出计划批注确认，不盲目一句“帮我做个片头”直接开干。
2. **给规矩（`gemini-frontend-design` + 参考片拆风格 + 已有视频技能复用）**：防第一版像 PPT；先从参考视频拆解 `STYLE_BIBLE.md` 与可机检的 `GOAL_CRITERIA.json`。
3. **拆开干（大活 `/swarm` 四并行 / 小活单 `Orchestrator`）**：按 **分镜 (`av-02`) / 画面 (`av-03`) / 配乐 (`av-04`) / 验收 (`av-05`)** 分工；小活直接由 `av-01` 单核执行，绝不瞎开 `/swarm` 烧额度。
4. **自己查（`/browser` + `/goal` + 全屏查看器逐帧 + 分离音轨实听）**：强制逐镜截图查字挤成一团/出框、锁定硬门槛指标、`scripts/av_crew_ctl.py verify` 跑 `ffprobe` 与分离音轨逐句听审。
5. **改到满意（红圈截图 + `/learn` + `/btw`）**：截图圈出局部位置修改；重复要求提过两遍用 `/learn` 记成永久规矩；长任务中用 `/btw` 不打断查进度。

## 1+4 成员分工

| 代号 | 角色 | 核心产出 | 权限 |
| :--- | :--- | :--- | :--- |
| `av-01-director-orchestrator` | 01 总控导演与调度官 | `GRILL_ANSWERS.json`、`PLAN.md`、双轨派单、`/learn` 沉淀 | 读写 |
| `av-02-storyboard-style-agent` | 02 分镜编剧与风格圣经官 | `STYLE_BIBLE.md`、`GOAL_CRITERIA.json`、`SCRIPT.md`、`STORYBOARD.json` | 读写 |
| `av-03-visual-motion-builder` | 03 画面动效与录屏施工官 | 代码动画 / 真实界面录屏 / 远端 GPU 渲染无声画面轨 | 读写 |
| `av-04-voice-audio-master` | 04 配音配乐与母带工程官 | 配音 + 整轨一次生成 BGM + `-14.0 LUFS` 混音 + 分离核验音轨 | 读写 |
| `av-05-browser-frame-qa` | 05 浏览器自查与逐帧验收官 | `/browser` 逐镜截图、`verify` 检查、`read_file` 看帧听音打分 | **纯只读** |

## 本地工程脚手架与门禁 CLI

```bash
# 1. 初始化项目骨架
python scripts/av_crew_ctl.py init --project "我的产品片头" --dir "./projects/我的产品片头" --mode code-anim

# 2. 查看 5 步当前进度
python scripts/av_crew_ctl.py status --dir "./projects/我的产品片头"

# 3. 第 4 步客观门禁校验（GOAL_CRITERIA.json + ffprobe 成片流核验）
python scripts/av_crew_ctl.py verify --dir "./projects/我的产品片头" --video "./projects/我的产品片头/03_并行制作/visuals/final.mp4"
```

## 致谢与许可

- 流程原型来源：YouTube 视频 [`UXpnm4ty8Rg`](https://www.youtube.com/watch?v=UXpnm4ty8Rg)（`08:54–11:33`《做动画、做视频的几招》）
- 内置 `skills/gemini-frontend-design` 源自 [`google-gemini/demolab`](https://github.com/google-gemini/demolab)，遵循 Apache-2.0 开源协议。
