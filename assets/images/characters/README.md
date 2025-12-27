把玩家造型改为图片的方法：

1. 把透明背景的 PNG 放到这个目录：
   `assets/images/characters/`

2. 按职业命名文件（全小写）：
   - `swordsman.png`
   - `mage.png`
   - `fighter.png`
   - `gunner.png`

3. 重启游戏：
   `python3 dnf_roguelike_game.py`

说明：
- 图片会自动缩放到角色尺寸（`FIGHTER_WIDTH` x `FIGHTER_HEIGHT`）
- 角色朝向会自动左右翻转
- 如果某个职业没放对应图片，会自动回退到当前的矩形角色（不会报错）


