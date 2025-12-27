"""
Frame-based animation helper (for character sprites).

Directory convention (example for swordsman):
  assets/images/characters/swordsman/idle_0.png ... idle_N.png
  assets/images/characters/swordsman/run_0.png ... run_N.png
  assets/images/characters/swordsman/attack_0.png ... attack_N.png
  assets/images/characters/swordsman/hit_0.png ... hit_N.png

Only loads frames if the folder & frames exist; otherwise caller can fallback to static sprite.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import pygame  # type: ignore


_NUM_RE = re.compile(r".*_(\d+)\.png$", re.IGNORECASE)


def project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def list_frame_paths(folder: str, prefix: str) -> List[str]:
    if not os.path.isdir(folder):
        return []
    found: List[Tuple[int, str]] = []
    for fn in os.listdir(folder):
        if not fn.lower().endswith(".png"):
            continue
        if not fn.lower().startswith(prefix.lower() + "_"):
            continue
        m = _NUM_RE.match(fn)
        if not m:
            continue
        found.append((int(m.group(1)), os.path.join(folder, fn)))
    found.sort(key=lambda x: x[0])
    return [p for _, p in found]


@dataclass
class ClipSpec:
    name: str
    fps: int = 12
    loop: bool = True
    hit_frame: Optional[int] = None  # triggers 1 time when reaching this frame (>=)


class Animator:
    def __init__(self, folder: str, render_size: Tuple[int, int], *, game_fps: int = 60):
        self.folder = folder
        self.render_size = (int(render_size[0]), int(render_size[1]))
        self.game_fps = max(1, int(game_fps))

        self._cache: Dict[str, List[pygame.Surface]] = {}
        self.clip: Optional[ClipSpec] = None
        self.frame_i: int = 0
        self._tick_acc: int = 0
        self._hit_fired: bool = False

    def has_clip(self, name: str) -> bool:
        return len(list_frame_paths(self.folder, name)) > 0

    def _load_frames(self, name: str) -> List[pygame.Surface]:
        if name in self._cache:
            return self._cache[name]
        paths = list_frame_paths(self.folder, name)
        frames: List[pygame.Surface] = []
        for p in paths:
            try:
                img = pygame.image.load(p).convert_alpha()
                img = pygame.transform.smoothscale(img, self.render_size)
                frames.append(img)
            except Exception:
                continue
        self._cache[name] = frames
        return frames

    def play(self, spec: ClipSpec, *, restart: bool = False):
        if self.clip and self.clip.name == spec.name and not restart:
            return
        frames = self._load_frames(spec.name)
        if not frames:
            self.clip = None
            return
        # 如果命中帧超出长度，自动夹到最后一帧，避免“永远不触发出手”
        if spec.hit_frame is not None:
            spec = ClipSpec(
                name=spec.name,
                fps=spec.fps,
                loop=spec.loop,
                hit_frame=min(max(0, int(spec.hit_frame)), len(frames) - 1),
            )
        self.clip = spec
        self.frame_i = 0
        self._tick_acc = 0
        self._hit_fired = False

    def update(self):
        if not self.clip:
            return
        frames = self._cache.get(self.clip.name) or self._load_frames(self.clip.name)
        if not frames:
            self.clip = None
            return

        ticks_per_frame = max(1, int(self.game_fps / max(1, self.clip.fps)))
        self._tick_acc += 1
        if self._tick_acc < ticks_per_frame:
            return
        self._tick_acc = 0

        self.frame_i += 1
        if self.frame_i >= len(frames):
            if self.clip.loop:
                self.frame_i = 0
                self._hit_fired = False
            else:
                self.frame_i = len(frames) - 1

    def pop_hit_event(self) -> bool:
        if not self.clip or self.clip.hit_frame is None:
            return False
        if self._hit_fired:
            return False
        if self.frame_i >= self.clip.hit_frame:
            self._hit_fired = True
            return True
        return False

    def get_frame(self) -> Optional[pygame.Surface]:
        if not self.clip:
            return None
        frames = self._cache.get(self.clip.name) or self._load_frames(self.clip.name)
        if not frames:
            return None
        idx = min(max(0, self.frame_i), len(frames) - 1)
        return frames[idx]


