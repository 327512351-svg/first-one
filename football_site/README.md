# Football Data Site (MVP)

一个“足球经理式”的**数据查阅站**：聚焦**当前赛季**的五大联赛，提供联赛/比赛/球队/球员页面与搜索、收藏。

## 目标（MVP）

- **强一致**：赛程 / 赛果 / 积分（优先保证）
- **尽力而为**：球员赛季统计、首发阵容、事件级数据（有则展示、无则不承诺）
- **公开免费数据**：只接入公开可访问的数据源，页面明确标注来源与更新时间

## 快速开始

1) 安装依赖（复用仓库根目录 `requirements.txt` 即可）

2) 初始化数据库

```bash
python3 -m football_site.cli init-db
```

3) 导入数据（会创建联赛/赛季并尝试抓取数据）

```bash
python3 -m football_site.cli ingest-all --season 2526
```

4) 启动 Web

```bash
python3 -m football_site.cli run
```

默认地址：`http://127.0.0.1:5005/football`

## 数据源（当前实现）

- `football-data.co.uk`：五大联赛的赛程/赛果（CSV）
- Wikidata：球队/球员基础资料的补全（可选，逐步完善）
- 预留：Wikipedia / 手工 CSV 导入（用于覆盖不足的场景）

## ID / 消歧策略（重要）

- **球队/球员主键**：本地自增 `id`（用于页面与关联）
- **跨来源统一标识**：优先用 **Wikidata QID**（存储在 `fs_teams.qid` / `fs_players.qid`）
  - 公开数据源（CSV）常用“球队名字符串”，会存在缩写/更名/同名问题
  - 解决方式：维护 `team_qids.json` 映射（normalized_name -> QID），并记录别名（`fs_team_aliases`）
- **同名球员**：MVP 使用 `(normalized_name, birth_date)` 作为弱唯一（见 `uq_fs_player_identity`）
示例映射文件：`football_site/data/mappings/team_qids.example.json`


