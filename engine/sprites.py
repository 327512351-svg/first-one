"""
Sprite loading & caching helpers.

Drop character images here:
  assets/images/characters/{class_name}.png

Supported class_name:
  swordsman, mage, fighter, gunner
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional, Tuple

import pygame  # type: ignore


def _project_root() -> str:
    # engine/ -> project root
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _character_path(class_name: str) -> str:
    return os.path.join(_project_root(), "assets", "images", "characters", f"{class_name}.png")

def _enemy_path(enemy_type: str) -> str:
    return os.path.join(_project_root(), "assets", "images", "enemies", f"{enemy_type}.png")


@lru_cache(maxsize=64)
def load_character_sprite(class_name: str, size: Tuple[int, int], facing: int) -> Optional[pygame.Surface]:
    """
    Returns a scaled (and optionally flipped) sprite Surface, or None if not found.
    facing: 1 (right) or -1 (left)
    """
    path = _character_path(class_name)
    if not os.path.exists(path):
        return None

    try:
        src = pygame.image.load(path).convert_alpha()
    except Exception:
        return None

    target_w, target_h = int(size[0]), int(size[1])
    if target_w <= 0 or target_h <= 0:
        return None

    # 等比缩放 + 居中填充（避免拉伸变形）
    sw, sh = src.get_width(), src.get_height()
    if sw <= 0 or sh <= 0:
        return None

    scale = min(target_w / sw, target_h / sh)
    new_w = max(1, int(sw * scale))
    new_h = max(1, int(sh * scale))

    try:
        scaled = pygame.transform.smoothscale(src, (new_w, new_h))
    except Exception:
        scaled = pygame.transform.scale(src, (new_w, new_h))

    canvas = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
    canvas.blit(scaled, ((target_w - new_w) // 2, (target_h - new_h) // 2))

    if facing < 0:
        canvas = pygame.transform.flip(canvas, True, False)

    return canvas


@lru_cache(maxsize=64)
def load_enemy_sprite(enemy_type: str, size: Tuple[int, int], facing: int) -> Optional[pygame.Surface]:
    """
    Returns a scaled (and optionally flipped) enemy sprite Surface, or None if not found.
    facing: 1 (right) or -1 (left)
    """
    path = _enemy_path(enemy_type)
    if not os.path.exists(path):
        return None

    try:
        src = pygame.image.load(path).convert_alpha()
    except Exception:
        return None

    target_w, target_h = int(size[0]), int(size[1])
    if target_w <= 0 or target_h <= 0:
        return None

    sw, sh = src.get_width(), src.get_height()
    if sw <= 0 or sh <= 0:
        return None

    scale = min(target_w / sw, target_h / sh)
    new_w = max(1, int(sw * scale))
    new_h = max(1, int(sh * scale))

    try:
        scaled = pygame.transform.smoothscale(src, (new_w, new_h))
    except Exception:
        scaled = pygame.transform.scale(src, (new_w, new_h))

    canvas = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
    canvas.blit(scaled, ((target_w - new_w) // 2, (target_h - new_h) // 2))

    if facing < 0:
        canvas = pygame.transform.flip(canvas, True, False)

    return canvas


