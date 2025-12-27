import pygame
import random
import math

# 初始化pygame
pygame.init()

# 游戏配置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
DARK_GREEN = (0, 100, 0)

# 坦克配置
TANK_SIZE = 30
TANK_SPEED = 3
BULLET_SPEED = 8
BULLET_SIZE = 5
ENEMY_SPAWN_RATE = 180  # 每180帧生成一个敌人

class Tank:
    def __init__(self, x, y, color, is_player=False):
        self.x = x
        self.y = y
        self.color = color
        self.angle = 0  # 角度（度）
        self.speed = TANK_SPEED
        self.is_player = is_player
        self.health = 3 if is_player else 1
        self.max_health = 3 if is_player else 1
        self.size = TANK_SIZE
        self.reload_time = 0
        self.reload_delay = 30 if is_player else 60
        
    def move_forward(self):
        rad = math.radians(self.angle)
        new_x = self.x + self.speed * math.sin(rad)
        new_y = self.y - self.speed * math.cos(rad)
        
        # 边界检测
        if 0 <= new_x <= SCREEN_WIDTH - self.size and 0 <= new_y <= SCREEN_HEIGHT - self.size:
            self.x = new_x
            self.y = new_y
    
    def move_backward(self):
        rad = math.radians(self.angle)
        new_x = self.x - self.speed * math.sin(rad)
        new_y = self.y + self.speed * math.cos(rad)
        
        # 边界检测
        if 0 <= new_x <= SCREEN_WIDTH - self.size and 0 <= new_y <= SCREEN_HEIGHT - self.size:
            self.x = new_x
            self.y = new_y
    
    def rotate_left(self):
        self.angle -= 3
    
    def rotate_right(self):
        self.angle += 3
    
    def can_shoot(self):
        return self.reload_time <= 0
    
    def shoot(self):
        if self.can_shoot():
            self.reload_time = self.reload_delay
            rad = math.radians(self.angle)
            bullet_x = self.x + self.size // 2 + (self.size // 2 + 5) * math.sin(rad)
            bullet_y = self.y + self.size // 2 - (self.size // 2 + 5) * math.cos(rad)
            return Bullet(bullet_x, bullet_y, self.angle, self.is_player)
        return None
    
    def update(self):
        if self.reload_time > 0:
            self.reload_time -= 1
    
    def draw(self, screen):
        # 绘制坦克主体
        tank_rect = pygame.Rect(self.x, self.y, self.size, self.size)
        pygame.draw.rect(screen, self.color, tank_rect)
        pygame.draw.rect(screen, BLACK, tank_rect, 2)
        
        # 绘制炮管
        rad = math.radians(self.angle)
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        end_x = center_x + (self.size // 2 + 10) * math.sin(rad)
        end_y = center_y - (self.size // 2 + 10) * math.cos(rad)
        pygame.draw.line(screen, BLACK, (center_x, center_y), (end_x, end_y), 4)
        
        # 绘制生命值条（仅对玩家）
        if self.is_player and self.health < self.max_health:
            bar_width = self.size
            bar_height = 5
            bar_x = self.x
            bar_y = self.y - 10
            health_ratio = self.health / self.max_health
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * health_ratio, bar_height))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def take_damage(self):
        self.health -= 1
        return self.health <= 0

class Bullet:
    def __init__(self, x, y, angle, is_player_bullet):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = BULLET_SPEED
        self.is_player_bullet = is_player_bullet
        self.size = BULLET_SIZE
        rad = math.radians(angle)
        self.vx = self.speed * math.sin(rad)
        self.vy = -self.speed * math.cos(rad)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
    
    def is_off_screen(self):
        return (self.x < 0 or self.x > SCREEN_WIDTH or 
                self.y < 0 or self.y > SCREEN_HEIGHT)
    
    def draw(self, screen):
        color = YELLOW if self.is_player_bullet else RED
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, 
                          self.size * 2, self.size * 2)

class Wall:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, BROWN, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
    
    def get_rect(self):
        return self.rect

class EnemyAI:
    def __init__(self, tank, player_tank, walls):
        self.tank = tank
        self.player_tank = player_tank
        self.walls = walls
        self.move_timer = 0
        self.rotate_timer = 0
        self.shoot_timer = 0
        self.state = 'patrol'  # 'patrol', 'chase', 'attack'
    
    def update(self):
        # 计算到玩家的距离
        dx = self.player_tank.x - self.tank.x
        dy = self.player_tank.y - self.tank.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # 如果玩家在视野内，切换到追击模式
        if distance < 300:
            self.state = 'chase'
        else:
            self.state = 'patrol'
        
        # 移动逻辑
        self.move_timer += 1
        if self.move_timer > 60:
            self.move_timer = 0
            # 随机移动
            if random.random() < 0.5:
                self.tank.move_forward()
        
        # 旋转逻辑 - 朝向玩家
        if self.state == 'chase':
            target_angle = math.degrees(math.atan2(dx, -dy))
            angle_diff = (target_angle - self.tank.angle + 180) % 360 - 180
            
            if abs(angle_diff) > 5:
                if angle_diff > 0:
                    self.tank.rotate_right()
                else:
                    self.tank.rotate_left()
            
            # 射击逻辑
            self.shoot_timer += 1
            if self.shoot_timer > 90 and abs(angle_diff) < 15:
                self.shoot_timer = 0
                return self.tank.shoot()
        else:
            # 巡逻模式 - 随机旋转
            self.rotate_timer += 1
            if self.rotate_timer > 30:
                self.rotate_timer = 0
                if random.random() < 0.5:
                    self.tank.rotate_left()
                else:
                    self.tank.rotate_right()
        
        return None

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("坦克大战")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_over = False
        self.score = 0
        self.enemy_spawn_timer = 0
        self.max_enemies = 5
        
        self.reset_game()
    
    def reset_game(self):
        # 创建玩家坦克
        self.player = Tank(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50, BLUE, is_player=True)
        
        # 创建敌人列表
        self.enemies = []
        self.enemy_ais = []
        
        # 创建子弹列表
        self.bullets = []
        
        # 创建墙壁
        self.walls = []
        self.create_walls()
        
        # 游戏状态
        self.game_over = False
        self.score = 0
        self.enemy_spawn_timer = 0
    
    def create_walls(self):
        # 创建一些随机墙壁
        wall_positions = [
            (100, 100, 80, 20),
            (300, 150, 20, 80),
            (500, 200, 100, 20),
            (200, 300, 20, 100),
            (600, 100, 20, 150),
            (150, 450, 100, 20),
            (400, 400, 80, 20),
        ]
        
        for x, y, w, h in wall_positions:
            self.walls.append(Wall(x, y, w, h))
    
    def spawn_enemy(self):
        if len(self.enemies) < self.max_enemies:
            # 在屏幕上方随机位置生成敌人
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(50, 150)
            enemy = Tank(x, y, RED)
            self.enemies.append(enemy)
            self.enemy_ais.append(EnemyAI(enemy, self.player, self.walls))
    
    def handle_collisions(self):
        # 子弹与墙壁碰撞
        for bullet in self.bullets[:]:
            for wall in self.walls:
                if bullet.get_rect().colliderect(wall.get_rect()):
                    self.bullets.remove(bullet)
                    break
        
        # 子弹与坦克碰撞
        for bullet in self.bullets[:]:
            if bullet.is_player_bullet:
                # 玩家子弹与敌人碰撞
                for i, enemy in enumerate(self.enemies[:]):
                    if bullet.get_rect().colliderect(enemy.get_rect()):
                        if enemy.take_damage():
                            self.enemies.remove(enemy)
                            if i < len(self.enemy_ais):
                                self.enemy_ais.pop(i)
                            self.score += 100
                        self.bullets.remove(bullet)
                        break
            else:
                # 敌人子弹与玩家碰撞
                if bullet.get_rect().colliderect(self.player.get_rect()):
                    if self.player.take_damage():
                        self.game_over = True
                    self.bullets.remove(bullet)
                    break
        
        # 坦克与墙壁碰撞（简单检测）
        for tank in [self.player] + self.enemies:
            for wall in self.walls:
                if tank.get_rect().colliderect(wall.get_rect()):
                    # 简单的碰撞响应 - 后退
                    tank.move_backward()
                    tank.move_backward()
    
    def update(self):
        if self.game_over:
            return
        
        # 更新玩家坦克
        self.player.update()
        
        # 更新敌人
        for enemy in self.enemies:
            enemy.update()
        
        # 更新AI
        for ai in self.enemy_ais[:]:
            bullet = ai.update()
            if bullet:
                self.bullets.append(bullet)
        
        # 更新子弹
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        
        # 生成敌人
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= ENEMY_SPAWN_RATE:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()
        
        # 处理碰撞
        self.handle_collisions()
    
    def draw(self):
        self.screen.fill(DARK_GREEN)
        
        # 绘制墙壁
        for wall in self.walls:
            wall.draw(self.screen)
        
        # 绘制玩家
        self.player.draw(self.screen)
        
        # 绘制敌人
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        # 绘制UI
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        health_text = font.render(f"生命: {self.player.health}", True, WHITE)
        self.screen.blit(health_text, (10, 50))
        
        enemies_text = font.render(f"敌人: {len(self.enemies)}", True, WHITE)
        self.screen.blit(enemies_text, (10, 90))
        
        # 游戏结束画面
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("游戏结束!", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, text_rect)
            
            final_score_font = pygame.font.Font(None, 48)
            final_score_text = final_score_font.render(f"最终得分: {self.score}", True, YELLOW)
            score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(final_score_text, score_rect)
            
            restart_font = pygame.font.Font(None, 36)
            restart_text = restart_font.render("按 R 键重新开始", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                elif event.key == pygame.K_SPACE and not self.game_over:
                    bullet = self.player.shoot()
                    if bullet:
                        self.bullets.append(bullet)
        
        if not self.game_over:
            keys = pygame.key.get_pressed()
            
            # 移动控制
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                self.player.move_forward()
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                self.player.move_backward()
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                self.player.rotate_left()
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                self.player.rotate_right()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()

