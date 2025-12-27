"""
MVP 字段清单（强一致 vs 有则展示）

说明：
- 强一致字段：页面/计算强依赖；缺失会影响核心体验
- 有则展示字段：数据源缺失/不稳定时允许为空，UI 需优雅降级
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class MatchCore:
    # 强一致
    league_code: str
    season: str
    kickoff_utc: Optional[str]  # ISO8601，数据源缺失时允许为空（但尽量补）
    matchday: Optional[int]
    home_team_name: str
    away_team_name: str
    status: str  # scheduled/finished
    home_score: Optional[int]
    away_score: Optional[int]

    # 有则展示
    venue: Optional[str] = None
    referee: Optional[str] = None


@dataclass(frozen=True)
class StandingCore:
    # 强一致（可以从 MatchCore 计算）
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    points: int


@dataclass(frozen=True)
class TeamCore:
    # 强一致
    name: str
    league_code: Optional[str] = None

    # 有则展示（Wikidata 等补全）
    qid: Optional[str] = None
    country: Optional[str] = None
    founded_year: Optional[int] = None
    homepage: Optional[str] = None


@dataclass(frozen=True)
class PlayerCore:
    # 强一致（MVP 可先只做“资料+所属”）
    name: str
    current_team_name: Optional[str] = None

    # 有则展示
    qid: Optional[str] = None
    birth_date: Optional[str] = None
    nationality: Optional[str] = None
    position: Optional[str] = None


