#!/usr/bin/env python3
"""
Generate an action library scaffold (folders + README + template config) for characters/enemies.

User will import frame images manually.

Usage:
  python3 tools/generate_action_library.py --kind character --name swordsman
  python3 tools/generate_action_library.py --kind enemy --name boss
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime


def project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


DEFAULT_ACTIONS = {
    "idle": {"fps": 10, "loop": True, "hit_frame": None, "recommended_frames": "6-12"},
    "run": {"fps": 12, "loop": True, "hit_frame": None, "recommended_frames": "6-10"},
    "light": {"fps": 14, "loop": False, "hit_frame": 2, "recommended_frames": "4-6"},
    "heavy": {"fps": 12, "loop": False, "hit_frame": 3, "recommended_frames": "6-10"},
    "ranged": {"fps": 12, "loop": False, "hit_frame": 2, "recommended_frames": "5-8"},
    "jump": {"fps": 14, "loop": False, "hit_frame": None, "recommended_frames": "3-6"},
    "hit": {"fps": 14, "loop": False, "hit_frame": None, "recommended_frames": "2-4"},
}


def write_readme(folder: str, kind: str, name: str):
    lines = []
    lines.append(f"{kind} 动作库：{name}")
    lines.append("")
    lines.append("把帧图放到本目录，命名规则：动作名_编号.png（编号从0开始连续）")
    lines.append("")
    for action, spec in DEFAULT_ACTIONS.items():
        rf = spec["recommended_frames"]
        hf = spec["hit_frame"]
        lines.append(f"- {action}: 推荐 {rf} 张" + (f"；出手帧建议：{hf}" if hf is not None else ""))
        lines.append(f"  - {action}_0.png, {action}_1.png, ...")
    lines.append("")
    lines.append("说明：")
    lines.append("- 只需要做“朝右”一套帧图，游戏会自动左右翻转")
    lines.append("- 出手帧(hit_frame)用于决定伤害/子弹在动画的哪一帧生效")
    lines.append("")
    with open(os.path.join(folder, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def write_config(folder: str, kind: str, name: str):
    cfg = {
        "kind": kind,
        "name": name,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "actions": {
            k: {kk: vv for kk, vv in v.items() if kk in ["fps", "loop", "hit_frame"]}
            for k, v in DEFAULT_ACTIONS.items()
        },
    }
    with open(os.path.join(folder, "actions.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["character", "enemy"], required=True)
    ap.add_argument("--name", required=True, help="folder name, e.g. swordsman / mage / boss")
    args = ap.parse_args()

    root = project_root()
    if args.kind == "character":
        folder = os.path.join(root, "assets", "images", "characters", args.name)
    else:
        folder = os.path.join(root, "assets", "images", "enemies", args.name)

    os.makedirs(folder, exist_ok=True)
    write_readme(folder, args.kind, args.name)
    write_config(folder, args.kind, args.name)
    print("Generated:", folder)


if __name__ == "__main__":
    main()


