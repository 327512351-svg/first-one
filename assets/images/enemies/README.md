把敌人造型改为图片的方法：

1. 把透明背景 PNG 放到：
   `assets/images/enemies/`

2. 按 enemy_type 命名（全小写）：
   - `goblin.png`
   - `zombie.png`
   - `archer.png`
   - `mage.png`
   - `bat.png`
   - `dragon.png`
   - `elite.png`
   - `boss.png`

3. 重启游戏：
   `python3 dnf_roguelike_game.py`

说明：
- 会自动等比缩放到角色尺寸（`FIGHTER_WIDTH` x `FIGHTER_HEIGHT`）
- 会按朝向自动左右翻转
- 没有对应图片会回退到矩形绘制（不会报错）


