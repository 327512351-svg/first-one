"""
音效与背景音乐系统（pygame.mixer）

约定目录（可选，缺省会用程序生成的占位音效/音乐）：
  assets/sounds/music/menu.wav
  assets/sounds/music/battle.wav
  assets/sounds/sfx/hit.wav
  assets/sounds/sfx/player_hit.wav
  assets/sounds/sfx/shoot.wav
  assets/sounds/sfx/enemy_down.wav
  assets/sounds/sfx/round_win.wav

设计目标：
- mixer 初始化失败（无音频设备等）也不会影响游戏运行
- 没有音频文件也能听到基本反馈（程序生成）
"""

from __future__ import annotations

import io
import math
import os
import wave
from dataclasses import dataclass
from typing import Dict, Optional

import pygame  # type: ignore


def _project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _path(*parts: str) -> str:
    return os.path.join(_project_root(), *parts)


def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def _gen_sine_wav_bytes(
    freq: float,
    duration_ms: int,
    volume: float = 0.35,
    *,
    sample_rate: int = 44100,
    attack_ms: int = 5,
    release_ms: int = 60,
) -> bytes:
    """Generate a mono 16-bit PCM WAV (bytes)."""
    n = max(1, int(sample_rate * duration_ms / 1000))
    a_n = max(1, int(sample_rate * attack_ms / 1000))
    r_n = max(1, int(sample_rate * release_ms / 1000))
    vol = max(0.0, min(1.0, volume))

    buf = bytearray()
    for i in range(n):
        t = i / sample_rate
        s = math.sin(2 * math.pi * freq * t)

        # simple ADSR-ish envelope
        env = 1.0
        if i < a_n:
            env = i / a_n
        elif i > n - r_n:
            env = max(0.0, (n - i) / r_n)

        v = int(32767 * vol * env * s)
        buf += int(v).to_bytes(2, byteorder="little", signed=True)

    out = io.BytesIO()
    with wave.open(out, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return out.getvalue()


def _gen_bgm_loop_wav_bytes(
    base_freq: float,
    duration_ms: int = 4000,
    volume: float = 0.18,
    *,
    sample_rate: int = 44100,
) -> bytes:
    """Generate a simple ambient loop (stacked sines) as WAV bytes."""
    n = max(1, int(sample_rate * duration_ms / 1000))
    vol = max(0.0, min(1.0, volume))

    freqs = [base_freq, base_freq * 1.25, base_freq * 1.5]
    buf = bytearray()
    for i in range(n):
        t = i / sample_rate
        s = 0.0
        for j, f in enumerate(freqs):
            s += math.sin(2 * math.pi * f * t + j)
        s /= len(freqs)

        # slow tremolo
        trem = 0.75 + 0.25 * math.sin(2 * math.pi * 0.35 * t)
        v = int(32767 * vol * trem * s)
        buf += int(v).to_bytes(2, byteorder="little", signed=True)

    out = io.BytesIO()
    with wave.open(out, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return out.getvalue()


@dataclass
class AudioConfig:
    sfx_volume: float = 0.7
    music_volume: float = 0.45
    muted: bool = False


class AudioManager:
    def __init__(self, config: Optional[AudioConfig] = None):
        self.config = config or AudioConfig()
        self.enabled = False
        self._sfx: Dict[str, pygame.mixer.Sound] = {}
        self._music_paths: Dict[str, str] = {}

    def init(self):
        """Init mixer (safe)."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
        except Exception:
            self.enabled = False
            return

        self._load_or_generate_assets()
        self.apply_volume()

    def apply_volume(self):
        if not self.enabled:
            return
        sfx_vol = 0.0 if self.config.muted else float(self.config.sfx_volume)
        music_vol = 0.0 if self.config.muted else float(self.config.music_volume)
        for s in self._sfx.values():
            try:
                s.set_volume(sfx_vol)
            except Exception:
                pass
        try:
            pygame.mixer.music.set_volume(music_vol)
        except Exception:
            pass

    def set_muted(self, muted: bool):
        self.config.muted = bool(muted)
        self.apply_volume()

    def toggle_mute(self):
        self.set_muted(not self.config.muted)

    def change_music_volume(self, delta: float):
        self.config.music_volume = max(0.0, min(1.0, self.config.music_volume + delta))
        self.apply_volume()

    def change_sfx_volume(self, delta: float):
        self.config.sfx_volume = max(0.0, min(1.0, self.config.sfx_volume + delta))
        self.apply_volume()

    def play_sfx(self, name: str):
        if not self.enabled or self.config.muted:
            return
        s = self._sfx.get(name)
        if not s:
            return
        try:
            s.play()
        except Exception:
            pass

    def play_music(self, name: str, loop: bool = True):
        if not self.enabled:
            return
        path = self._music_paths.get(name)
        if not path:
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1 if loop else 0)
        except Exception:
            pass

    def stop_music(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

    def _load_sound_from_path(self, path: str) -> Optional[pygame.mixer.Sound]:
        if not os.path.exists(path):
            return None
        try:
            return pygame.mixer.Sound(path)
        except Exception:
            return None

    def _load_sound_from_wav_bytes(self, wav_bytes: bytes) -> Optional[pygame.mixer.Sound]:
        try:
            return pygame.mixer.Sound(file=io.BytesIO(wav_bytes))
        except Exception:
            return None

    def _load_or_generate_assets(self):
        # Paths
        music_dir = _path("assets", "sounds", "music")
        sfx_dir = _path("assets", "sounds", "sfx")
        gen_dir = _path("assets", "sounds", "generated")
        _ensure_dir(music_dir)
        _ensure_dir(sfx_dir)
        _ensure_dir(gen_dir)

        # Music (prefer user-provided)
        menu_music = _path("assets", "sounds", "music", "menu.wav")
        battle_music = _path("assets", "sounds", "music", "battle.wav")

        if not os.path.exists(menu_music):
            # generate and persist
            data = _gen_bgm_loop_wav_bytes(110.0, duration_ms=5000, volume=0.16)
            with open(_path("assets", "sounds", "generated", "menu.wav"), "wb") as f:
                f.write(data)
            menu_music = _path("assets", "sounds", "generated", "menu.wav")

        if not os.path.exists(battle_music):
            data = _gen_bgm_loop_wav_bytes(92.0, duration_ms=5000, volume=0.18)
            with open(_path("assets", "sounds", "generated", "battle.wav"), "wb") as f:
                f.write(data)
            battle_music = _path("assets", "sounds", "generated", "battle.wav")

        self._music_paths["menu"] = menu_music
        self._music_paths["battle"] = battle_music

        # SFX (prefer user-provided, fallback generated)
        sfx_map = {
            "hit": ("hit.wav", 740.0, 70, 0.35),
            "player_hit": ("player_hit.wav", 220.0, 120, 0.40),
            "shoot": ("shoot.wav", 980.0, 45, 0.30),
            "enemy_down": ("enemy_down.wav", 160.0, 180, 0.42),
            "round_win": ("round_win.wav", 880.0, 220, 0.38),
        }

        for key, (fname, freq, dur, vol) in sfx_map.items():
            p = _path("assets", "sounds", "sfx", fname)
            snd = self._load_sound_from_path(p)
            if snd is None:
                snd = self._load_sound_from_wav_bytes(_gen_sine_wav_bytes(freq, dur, vol))
            if snd is not None:
                self._sfx[key] = snd


