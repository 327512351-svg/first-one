"""
轻量视觉特效系统（不依赖外部资源）

- 伤害飘字
- 命中粒子火花
- 轻微屏幕震动（仅作用于场景层，HUD不震动）
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame  # type: ignore


Color = Tuple[int, int, int]


@dataclass
class DamageNumber:
    x: float
    y: float
    value: int
    color: Color
    lifetime: int = 45
    vy: float = -1.2
    vx: float = 0.0
    alpha: int = 255

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy -= 0.02  # 轻微上飘加速感
        self.lifetime -= 1
        self.alpha = max(0, int(255 * (self.lifetime / 45)))

    def alive(self) -> bool:
        return self.lifetime > 0 and self.alpha > 0


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: Color
    radius: float
    lifetime: int
    alpha: int = 255

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.12  # 重力
        self.vx *= 0.97
        self.vy *= 0.97
        self.lifetime -= 1
        self.alpha = max(0, int(255 * (self.lifetime / max(1, self.lifetime + 10))))

    def alive(self) -> bool:
        return self.lifetime > 0 and self.radius > 0.2 and self.alpha > 0


class ScreenShake:
    def __init__(self):
        self.timer = 0
        self.strength = 0.0

    def trigger(self, strength: float, duration: int):
        # 叠加强度/时间
        self.timer = max(self.timer, duration)
        self.strength = max(self.strength, strength)

    def update(self):
        if self.timer > 0:
            self.timer -= 1
            # 衰减强度
            self.strength *= 0.92
            if self.timer <= 0:
                self.strength = 0.0

    def get_offset(self) -> Tuple[int, int]:
        if self.timer <= 0 or self.strength <= 0.05:
            return (0, 0)
        dx = int(random.uniform(-self.strength, self.strength))
        dy = int(random.uniform(-self.strength, self.strength))
        return (dx, dy)


class EffectManager:
    def __init__(self):
        self.damage_numbers: List[DamageNumber] = []
        self.particles: List[Particle] = []
        self.shake = ScreenShake()

        # 字体（懒加载/兜底）
        self._font_small = None
        self._font_large = None

    def clear(self):
        self.damage_numbers.clear()
        self.particles.clear()
        self.shake.timer = 0
        self.shake.strength = 0.0

    def trigger_hit(
        self,
        x: float,
        y: float,
        damage: int,
        *,
        crit: bool = False,
        heavy: bool = False,
        color: Color = (255, 255, 255),
    ):
        # 飘字
        num_color: Color
        if crit:
            num_color = (255, 220, 80)
        elif heavy:
            num_color = (255, 170, 60)
        else:
            num_color = color

        self.damage_numbers.append(
            DamageNumber(
                x=x + random.uniform(-8, 8),
                y=y + random.uniform(-10, 2),
                value=damage,
                color=num_color,
                lifetime=55 if crit else 45,
                vy=-1.6 if crit else -1.2,
                vx=random.uniform(-0.25, 0.25),
            )
        )

        # 粒子火花
        sparks = 14 if crit else 10
        base_color = (255, 240, 200) if crit else (240, 240, 240)
        for _ in range(sparks):
            angle = random.uniform(0, 3.14159 * 2)
            speed = random.uniform(1.2, 4.0) * (1.25 if heavy else 1.0)
            vx = speed * random.uniform(-1.0, 1.0)
            vy = -abs(speed) * random.uniform(0.2, 1.0)
            c = base_color if random.random() < 0.7 else num_color
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=vx,
                    vy=vy,
                    color=c,
                    radius=random.uniform(1.5, 3.5) * (1.25 if crit else 1.0),
                    lifetime=random.randint(18, 32) + (10 if crit else 0),
                )
            )

        # 屏幕震动（轻量）
        if crit:
            self.shake.trigger(7.0, 14)
        elif heavy:
            self.shake.trigger(4.5, 10)
        else:
            self.shake.trigger(2.5, 7)

    def update(self):
        self.shake.update()

        for dn in self.damage_numbers:
            dn.update()
        self.damage_numbers = [d for d in self.damage_numbers if d.alive()]

        for p in self.particles:
            p.update()
            p.radius *= 0.97
        self.particles = [p for p in self.particles if p.alive()]

    def get_camera_offset(self) -> Tuple[int, int]:
        return self.shake.get_offset()

    def _get_font(self, size: int) -> pygame.font.Font:
        try:
            from ui.font_utils import get_font  # 延迟导入，避免循环依赖
            return get_font(size)
        except Exception:
            return pygame.font.Font(None, size)

    def draw(self, surface: pygame.Surface):
        # 粒子
        for p in self.particles:
            s = pygame.Surface((int(p.radius * 2 + 2), int(p.radius * 2 + 2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p.color, min(255, p.alpha)), (s.get_width() // 2, s.get_height() // 2), int(p.radius))
            surface.blit(s, (p.x - s.get_width() // 2, p.y - s.get_height() // 2))

        # 伤害飘字（后画，保证在上层）
        for d in self.damage_numbers:
            font = self._get_font(34 if d.lifetime > 45 else 26)
            txt = font.render(str(d.value), True, d.color)
            txt.set_alpha(d.alpha)
            surface.blit(txt, (int(d.x), int(d.y)))


