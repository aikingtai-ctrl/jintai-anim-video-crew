#!/usr/bin/env python3
"""
av_crew_ctl.py — CLI scaffold and objective gate verifier for jintai-anim-video-crew.
Pure Python stdlib + optional ffprobe invocation (read-only). UTF-8 safe on Windows.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


MODE_DEFAULTS: dict[str, dict[str, Any]] = {
    "code-anim": {
        "description": "HTML/CSS/SVG/Three.js/HyperFrames/Remotion 代码动效视频",
        "target_fps": 60,
        "target_duration_sec": 20.0,
        "duration_tolerance_sec": 2.0,
        "target_width": 1920,
        "target_height": 1080,
        "target_lufs": -14.0,
        "require_browser_screenshots": True,
        "require_audio_ear_check": True,
        "recommended_skills": [
            "gemini-frontend-design",
            "hyperframes",
            "remotion-best-practices",
            "jintai-motion-3d-router",
            "anatomy",
        ],
    },
    "product-demo": {
        "description": "真实产品 UI / CLI / SDK 录屏 + 动效包装演示片",
        "target_fps": 30,
        "target_duration_sec": 45.0,
        "duration_tolerance_sec": 5.0,
        "target_width": 1920,
        "target_height": 1080,
        "target_lufs": -14.0,
        "require_browser_screenshots": True,
        "require_audio_ear_check": True,
        "recommended_skills": [
            "gemini-frontend-design",
            "openmontage",
            "breeze-tts",
            "ace-step",
            "audio-design",
        ],
    },
    "ai-hybrid": {
        "description": "远端 GPU AI 生图生视频 + 配音配乐混剪短片",
        "target_fps": 24,
        "target_duration_sec": 30.0,
        "duration_tolerance_sec": 3.0,
        "target_width": 1920,
        "target_height": 1080,
        "target_lufs": -14.0,
        "require_browser_screenshots": False,
        "require_audio_ear_check": True,
        "recommended_skills": [
            "openmontage",
            "h3-film-pipeline",
            "minimax-h3-image-director",
            "jintai-b-topaz-blender-mcp",
            "breeze-tts",
            "ace-step",
        ],
    },
}

STEP_DIRS = [
    "01_需求与计划",
    "02_规矩与风格圣经",
    "03_并行制作/storyboard",
    "03_并行制作/visuals",
    "03_并行制作/audio",
    "04_自查与门禁/qa_frames",
    "05_修改与沉淀",
]


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_rate(rate_str: str | None) -> float | None:
    if not rate_str or rate_str == "0/0":
        return None
    if "/" in rate_str:
        num_s, den_s = rate_str.split("/", 1)
        try:
            den = float(den_s)
            return float(num_s) / den if den > 0 else None
        except ValueError:
            return None
    try:
        return float(rate_str)
    except ValueError:
        return None


def cmd_init(args: argparse.Namespace) -> int:
    project_dir = Path(args.dir).resolve()
    mode = args.mode
    cfg = MODE_DEFAULTS[mode]

    for rel in STEP_DIRS:
        (project_dir / rel).mkdir(parents=True, exist_ok=True)

    state_path = project_dir / "PROJECT_STATE.json"
    if state_path.exists() and not args.force:
        print(f"ERROR: {state_path} already exists (pass --force to overwrite).", file=sys.stderr)
        return 2

    state = {
        "project": args.project,
        "mode": mode,
        "created_at": _now_iso(),
        "crew": "jintai-anim-video-crew",
        "model_tier": "Gemini 4 Neon (High)",
        "dispatch_strategy": "orchestrator-or-swarm-on-demand",
        "recommended_skills": cfg["recommended_skills"],
    }
    _write_json(state_path, state)

    grill = {
        "project": args.project,
        "mode": mode,
        "confirmed": False,
        "questions": {
            "duration_and_fps": f"{cfg['target_duration_sec']}s @ {cfg['target_fps']}fps",
            "aspect_and_resolution": f"{cfg['target_width']}x{cfg['target_height']}",
            "visual_direction": "待 /grill-me 确认",
            "shot_count": 4,
            "voiceover_and_bgm": "远端自然配音 + 整轨一次生成无歌词BGM (-14.0 LUFS)",
        },
    }
    _write_json(project_dir / "01_需求与计划/GRILL_ANSWERS.json", grill)

    plan_md = f"""# 制作计划（{args.project}）

- **模式**：`{mode}`（{cfg['description']}）
- **状态**：待 `/grill-me` 与 `/plan` 确认后勾选执行

## 第 1 步 · 想清楚
- [ ] 完成 `GRILL_ANSWERS.json` 并置 `confirmed = true`
- [ ] 确认以下分阶段执行方案

## 第 2 步 · 给规矩
- [ ] 套用 `gemini-frontend-design`（Web/动效必选）或拆解参考片至 `02_规矩与风格圣经/STYLE_BIBLE.md`
- [ ] 锁死 `02_规矩与风格圣经/GOAL_CRITERIA.json`

## 第 3 步 · 拆开干
- [ ] 小活由 `av-01` 单核闭环；大活按 分镜(`av-02`) / 画面(`av-03`) / 配乐(`av-04`) / 验收(`av-05`) 并行推进
- [ ] 重算力一律走 远端 GPU 节点（本机零 CUDA 推理），本机 `ffmpeg` 限 `-threads 2`

## 第 4 步 · 自己查
- [ ] `/browser` 逐镜截图检查无重叠/溢字
- [ ] 运行 `av_crew_ctl.py verify --dir "{project_dir}" --video "<成片.mp4>"`
- [ ] `av-05` 只读盲审抽帧图与分离音轨 (`read_file`) 签发 `PASS >= 9.0`

## 第 5 步 · 改到满意
- [ ] 红圈截图局部修改记入 `05_修改与沉淀/ANNOTATIONS.md`
- [ ] 重复纠偏 >= 2 次用 `/learn` 沉淀至 `05_修改与沉淀/LEARNED_RULES.md`
"""
    _write_text(project_dir / "01_需求与计划/PLAN.md", plan_md)

    style_bible = f"""# 风格圣经（STYLE_BIBLE · {args.project}）

> 第 2 步「给规矩」核心约束文件。若有参考视频，请先用 `rea-video` 拆解后填入真实参数，禁止只写“高级一点”。

## 1. 审美方向与防 PPT 红线
- 主题来源：（写明真实材质/行业语境，禁用默认暖米黄或暗紫霓虹模板）
- 布局规则：每屏 1 个主视觉焦点，禁用空洞卡片墙、禁止 `<13px` 微缩文字、禁止 `transition: all`

## 2. 色彩 Token
- 主背景 (`--bg-canvas`): `#0F141B`
- 次级表面 (`--bg-surface`): `#18202B`
- 主文字 (`--text-primary`): `#F3F6FA`（对比度 >= 4.5:1）
- 强调色 (`--accent`): `#F59E0B`

## 3. 字体与动态曲线
- 主字体族：不超过 2 套字体，数字启用 `tabular-nums`
- 缓动曲线：`cubic-bezier(0.22, 1, 0.36, 1)`，交互时长 `160ms–220ms`，遵循 `prefers-reduced-motion`

## 4. 参考片拆解记录（如有）
- 参考链接/文件名：待填
- 景别节奏 / 转场拍点 / 字幕安全框：待填
"""
    _write_text(project_dir / "02_规矩与风格圣经/STYLE_BIBLE.md", style_bible)

    goal_criteria = {
        "project": args.project,
        "mode": mode,
        "target_fps": cfg["target_fps"],
        "target_duration_sec": cfg["target_duration_sec"],
        "duration_tolerance_sec": cfg["duration_tolerance_sec"],
        "target_width": cfg["target_width"],
        "target_height": cfg["target_height"],
        "target_lufs": cfg["target_lufs"],
        "require_audio_stream": True,
        "require_browser_screenshots": cfg["require_browser_screenshots"],
        "require_audio_ear_check": cfg["require_audio_ear_check"],
        "min_qa_score": 9.0,
    }
    _write_json(project_dir / "02_规矩与风格圣经/GOAL_CRITERIA.json", goal_criteria)

    _write_text(
        project_dir / "03_并行制作/storyboard/SCRIPT.md",
        f"# 逐字台词与时间码（{args.project}）\n\n| 镜号 | 起止时间 | 画面内容 | 口播/旁白逐字稿 |\n| :--- | :--- | :--- | :--- |\n| S01 | 00:00-00:05 | 开场定调 | （待填写） |\n",
    )
    _write_json(
        project_dir / "03_并行制作/storyboard/STORYBOARD.json",
        {"project": args.project, "shots": [{"id": "S01", "start": 0.0, "end": 5.0, "visual": "开场", "camera": "static"}]},
    )
    _write_text(
        project_dir / "05_修改与沉淀/ANNOTATIONS.md",
        "# 红圈截图局部修改记录\n\n- （示例）`[S02 @ 00:07]` 红圈区域：主角/主标题放大 15%，避免右边缘裁切。\n",
    )
    _write_text(
        project_dir / "05_修改与沉淀/LEARNED_RULES.md",
        "# `/learn` 沉淀规矩台账\n\n- 同一修改要求出现第 2 遍时，立即记录于此并执行 `/learn` 写入全局或工作组规矩。\n",
    )

    print(f"Initialized jintai-anim-video-crew project at: {project_dir}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    project_dir = Path(args.dir).resolve()
    required = [
        "PROJECT_STATE.json",
        "01_需求与计划/GRILL_ANSWERS.json",
        "01_需求与计划/PLAN.md",
        "02_规矩与风格圣经/STYLE_BIBLE.md",
        "02_规矩与风格圣经/GOAL_CRITERIA.json",
        "03_并行制作/storyboard/SCRIPT.md",
        "03_并行制作/storyboard/STORYBOARD.json",
        "05_修改与沉淀/ANNOTATIONS.md",
        "05_修改与沉淀/LEARNED_RULES.md",
    ]
    missing = [rel for rel in required if not (project_dir / rel).exists()]
    qa_frames = list((project_dir / "04_自查与门禁/qa_frames").glob("*")) if (project_dir / "04_自查与门禁/qa_frames").exists() else []
    verify_file = project_dir / "04_自查与门禁/VERIFY_RESULT.json"
    print(f"Project Dir : {project_dir}")
    print(f"Missing Docs: {len(missing)} {missing if missing else '(none)'}")
    print(f"QA Frames   : {len(qa_frames)}")
    print(f"Verify File : {'YES' if verify_file.exists() else 'NO'}")
    if (project_dir / "01_需求与计划/GRILL_ANSWERS.json").exists():
        grill = _read_json(project_dir / "01_需求与计划/GRILL_ANSWERS.json")
        print(f"Step1 Grill : confirmed={grill.get('confirmed')}")
    return 0 if not missing else 1


def _probe_video(video_path: Path) -> tuple[dict[str, Any] | None, str | None]:
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin:
        return None, "ffprobe not found in PATH"
    cmd = [
        ffprobe_bin,
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        str(video_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        return None, f"ffprobe failed (rc={proc.returncode}): {proc.stderr.strip()}"
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return None, f"ffprobe invalid json: {exc}"
    if proc.stderr.strip():
        return None, f"ffprobe reported stream warnings/errors: {proc.stderr.strip()}"
    return data, None


def cmd_verify(args: argparse.Namespace) -> int:
    project_dir = Path(args.dir).resolve()
    failures: list[str] = []
    checks: dict[str, Any] = {}

    goal_path = project_dir / "02_规矩与风格圣经/GOAL_CRITERIA.json"
    grill_path = project_dir / "01_需求与计划/GRILL_ANSWERS.json"
    style_path = project_dir / "02_规矩与风格圣经/STYLE_BIBLE.md"

    for p in (goal_path, grill_path, style_path):
        if not p.exists():
            failures.append(f"Missing required artifact: {p}")

    goal: dict[str, Any] = {}
    if goal_path.exists():
        goal = _read_json(goal_path)
        required_keys = [
            "target_fps",
            "target_duration_sec",
            "duration_tolerance_sec",
            "target_width",
            "target_height",
            "target_lufs",
        ]
        for k in required_keys:
            if k not in goal:
                failures.append(f"GOAL_CRITERIA.json missing key: {k}")

    if grill_path.exists():
        grill = _read_json(grill_path)
        checks["grill_confirmed"] = bool(grill.get("confirmed"))
        if args.require_confirmed and not grill.get("confirmed"):
            failures.append("Step 1 GRILL_ANSWERS.json has confirmed=false")

    if goal.get("require_browser_screenshots"):
        shots_dir = project_dir / "04_自查与门禁/qa_frames"
        shots = [f for f in shots_dir.glob("*") if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}] if shots_dir.exists() else []
        checks["qa_screenshot_count"] = len(shots)
        if args.strict_assets and len(shots) == 0:
            failures.append("require_browser_screenshots=true but 0 images in 04_自查与门禁/qa_frames/")

    if goal.get("require_audio_ear_check"):
        audio_files = list((project_dir / "04_自查与门禁").glob("final_audio_extracted.*"))
        checks["separated_audio_files"] = [f.name for f in audio_files]
        if args.strict_assets and len(audio_files) == 0:
            failures.append("require_audio_ear_check=true but no final_audio_extracted.* in 04_自查与门禁/")

    if args.video:
        video_path = Path(args.video).resolve()
        checks["video_path"] = str(video_path)
        if not video_path.exists():
            failures.append(f"Video file not found: {video_path}")
        else:
            probe, err = _probe_video(video_path)
            if err or probe is None:
                failures.append(err or "Unknown ffprobe error")
            else:
                streams = probe.get("streams", [])
                v_streams = [s for s in streams if s.get("codec_type") == "video"]
                a_streams = [s for s in streams if s.get("codec_type") == "audio"]
                if not v_streams:
                    failures.append("Video has 0 video streams")
                else:
                    vs = v_streams[0]
                    w = int(vs.get("width") or 0)
                    h = int(vs.get("height") or 0)
                    fps = _parse_rate(vs.get("avg_frame_rate")) or _parse_rate(vs.get("r_frame_rate"))
                    dur = float((probe.get("format") or {}).get("duration") or vs.get("duration") or 0.0)
                    checks["video_actual"] = {
                        "codec": vs.get("codec_name"),
                        "width": w,
                        "height": h,
                        "fps": round(fps, 3) if fps else None,
                        "duration_sec": round(dur, 3),
                        "audio_streams": len(a_streams),
                    }
                    if "target_width" in goal and w != int(goal["target_width"]):
                        failures.append(f"Width mismatch: actual={w}, target={goal['target_width']}")
                    if "target_height" in goal and h != int(goal["target_height"]):
                        failures.append(f"Height mismatch: actual={h}, target={goal['target_height']}")
                    if "target_fps" in goal and fps is not None:
                        if abs(fps - float(goal["target_fps"])) > 0.5:
                            failures.append(f"FPS mismatch: actual={fps:.2f}, target={goal['target_fps']}")
                    if "target_duration_sec" in goal:
                        tol = float(goal.get("duration_tolerance_sec", 2.0))
                        if abs(dur - float(goal["target_duration_sec"])) > tol:
                            failures.append(
                                f"Duration mismatch: actual={dur:.2f}s, target={goal['target_duration_sec']}s +/- {tol}s"
                            )
                    if goal.get("require_audio_stream", True) and len(a_streams) == 0:
                        failures.append("require_audio_stream=true but video has 0 audio streams")

    verdict = "PASS" if not failures else "FAIL"
    result = {
        "verdict": verdict,
        "checked_at": _now_iso(),
        "project_dir": str(project_dir),
        "checks": checks,
        "failures": failures,
    }
    _write_json(project_dir / "04_自查与门禁/VERIFY_RESULT.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if verdict == "PASS" else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="jintai-anim-video-crew 5-step project controller")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a 5-step animation/video workspace")
    p_init.add_argument("--project", required=True, help="Project name")
    p_init.add_argument("--dir", required=True, help="Target project directory")
    p_init.add_argument("--mode", choices=list(MODE_DEFAULTS.keys()), default="code-anim")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing PROJECT_STATE.json")
    p_init.set_defaults(func=cmd_init)

    p_status = sub.add_parser("status", help="Inspect current 5-step artifact completeness")
    p_status.add_argument("--dir", required=True, help="Project directory")
    p_status.set_defaults(func=cmd_status)

    p_verify = sub.add_parser("verify", help="Verify GOAL_CRITERIA.json and optional video stream via ffprobe")
    p_verify.add_argument("--dir", required=True, help="Project directory")
    p_verify.add_argument("--video", help="Rendered MP4/MOV file to inspect with ffprobe")
    p_verify.add_argument("--require-confirmed", action="store_true", help="Fail if GRILL_ANSWERS.json confirmed=false")
    p_verify.add_argument("--strict-assets", action="store_true", help="Fail if QA screenshots or separated audio are missing")
    p_verify.set_defaults(func=cmd_verify)

    return parser


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
