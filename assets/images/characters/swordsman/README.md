剑士动画帧测试素材放置说明（仅测试用）：

把帧图放到本目录，命名规则如下（从 0 开始连续编号）：

- idle 待机：
  - idle_0.png, idle_1.png, ...
- run 移动：
  - run_0.png, run_1.png, ...
- attack 攻击（重击）：
- heavy 重击：
  - heavy_0.png, heavy_1.png, ...
  - 当前默认出手帧：第 2 帧（hit_frame=2）
- light 轻击：
  - light_0.png, light_1.png, ...
  - 当前默认出手帧：第 2 帧（hit_frame=2）
- ranged 远程攻击（子弹在出手帧发射）：
  - ranged_0.png, ranged_1.png, ...
  - 当前默认出手帧：第 2 帧（hit_frame=2）
- jump 跳跃：
  - jump_0.png, jump_1.png, ...
- hit 受击：
  - hit_0.png, hit_1.png, ...

说明：
- 只需要做“朝右”一套帧图，游戏会自动左右翻转
- 如果这里没有 idle_* 帧图，剑士会继续使用 `assets/images/characters/swordsman.png` 静态图


