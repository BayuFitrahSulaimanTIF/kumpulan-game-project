import math
import random
import sys
from typing import List, Optional, Sequence, Tuple

import pygame

# =========================
# Konfigurasi Game
# =========================
WIDTH, HEIGHT = 600, 700
UI_HEIGHT = 70
GAME_HEIGHT = HEIGHT - UI_HEIGHT
FPS = 60
TITLE = "Neon Guardian vs The Core"

# Warna
BLACK = (6, 8, 18)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
PURPLE = (180, 60, 255)
RED = (255, 70, 70)
GOLD = (255, 215, 0)
ORANGE = (255, 140, 0)
YELLOW = (255, 255, 0)
GREEN = (70, 255, 70)
BLUE = (0, 170, 255)
PINK = (255, 110, 200)
DARK_GRAY = (35, 38, 48)


# =========================
# Kelas Dasar (Inheritance)
# =========================
class GameObject:
    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.color = color
        self.alive = True

    def update(self, *args, **kwargs) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        pass


class Ship(GameObject):
    def __init__(
        self,
        x: float,
        y: float,
        color: Tuple[int, int, int],
        hp: int,
        radius: int,
    ):
        super().__init__(x, y, color)
        self.max_hp = hp
        self.hp = hp
        self.radius = radius

    def take_damage(self, amount: int) -> None:
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def collides_with_point(self, px: float, py: float, extra: float = 0) -> bool:
        return math.hypot(self.x - px, self.y - py) <= self.radius + extra


class Bullet(GameObject):
    def __init__(
        self,
        x: float,
        y: float,
        angle: float,
        speed: float,
        color: Tuple[int, int, int],
        damage: int = 10,
        radius: int = 4,
    ):
        super().__init__(x, y, color)
        self.angle = angle
        self.speed = speed
        self.damage = damage
        self.radius = radius

    def update(self) -> None:
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        if self.y < -60 or self.y > GAME_HEIGHT + 60 or self.x < -60 or self.x > WIDTH + 60:
            self.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)


class LaserBullet(Bullet):
    def __init__(
        self,
        x: float,
        y: float,
        angle: float,
        speed: float,
        color: Tuple[int, int, int],
        damage: int = 12,
        radius: int = 5,
        length: int = 42,
    ):
        super().__init__(x, y, angle, speed, color, damage, radius)
        self.length = length

    def draw(self, surface: pygame.Surface) -> None:
        end_x = self.x + math.cos(self.angle) * self.length
        end_y = self.y + math.sin(self.angle) * self.length
        pygame.draw.line(surface, self.color, (self.x, self.y), (end_x, end_y), self.radius * 2)
        pygame.draw.line(surface, WHITE, (self.x, self.y), (end_x, end_y), max(1, self.radius // 2))


class ExplosionParticle(GameObject):
    def __init__(self, x: float, y: float, color: Optional[Tuple[int, int, int]] = None):
        super().__init__(x, y, color or random.choice([RED, ORANGE, YELLOW, WHITE]))
        self.vx = random.uniform(-5.5, 5.5)
        self.vy = random.uniform(-5.5, 5.5)
        self.life = random.randint(18, 40)
        self.size = random.randint(2, 5)

    def update(self) -> None:
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, self.size))


class DropItem(GameObject):
    ITEM_WEIGHTS = [45, 20, 20, 15]
    ITEM_TYPES = ("power", "shield", "drone", "life")
    ITEM_COLORS = {
        "power": GOLD,
        "shield": CYAN,
        "drone": GREEN,
        "life": PINK,
    }

    def __init__(self, x: float, y: float):
        item_type = random.choices(self.ITEM_TYPES, weights=self.ITEM_WEIGHTS, k=1)[0]
        super().__init__(x, y, self.ITEM_COLORS[item_type])
        self.item_type = item_type
        self.timer = 0.0
        self.radius = 12

    def update(self) -> None:
        self.y += 2.1
        self.timer += 0.1
        self.x += math.sin(self.timer) * 1.2
        if self.y > GAME_HEIGHT + 20:
            self.alive = False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)
        label = font.render(self.item_type[0].upper(), True, WHITE)
        surface.blit(label, (self.x - 5, self.y - 8))


class Player(Ship):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, BLUE, hp=100, radius=24)
        self.lives = 3
        self.power_level = 1
        self.shield_timer = 180
        self.shoot_cooldown = 0
        self.invincible_blink_timer = 0
        self.speed = 7.5
        self.drones: List["Drone"] = []

    def move(self, keys: Sequence[bool]) -> None:
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed

        self.x = max(30, min(WIDTH - 30, self.x + dx))
        self.y = max(80, min(GAME_HEIGHT - 30, self.y + dy))

    def update(self) -> None:
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.shield_timer > 0:
            self.shield_timer -= 1
        self.invincible_blink_timer += 1

    def shoot(self) -> List[Bullet]:
        if self.shoot_cooldown > 0:
            return []

        self.shoot_cooldown = 7
        bullets: List[Bullet] = []
        capped_power = min(self.power_level, 10)
        base_damage = 10 + capped_power

        if capped_power <= 5:
            for i in range(capped_power):
                offset = (i - (capped_power - 1) / 2) * 10
                bullets.append(Bullet(self.x + offset, self.y - 25, -math.pi / 2, 14, WHITE, base_damage, 4))
        else:
            laser_count = 1 + (capped_power - 6) // 2
            width = min(20, 5 + capped_power - 5)
            for i in range(laser_count):
                offset = (i - (laser_count - 1) / 2) * 25
                bullets.append(LaserBullet(self.x + offset, self.y - 32, -math.pi / 2, 18, BLUE, base_damage, width))
        return bullets

    def respawn(self) -> None:
        self.hp = self.max_hp
        self.shield_timer = 220
        self.x = WIDTH // 2
        self.y = GAME_HEIGHT - 90
        self.power_level = max(1, self.power_level - 1)

    def add_drone(self) -> None:
        if len(self.drones) < 2:
            side = 1 if len(self.drones) == 0 else -1
            self.drones.append(Drone(self, side))

    def draw(self, surface: pygame.Surface) -> None:
        if self.shield_timer > 0 and (self.invincible_blink_timer // 5) % 2 == 0:
            return

        fire_height = random.randint(14, 22)
        x, y = self.x, self.y
        pygame.draw.polygon(surface, ORANGE, [(x - 5, y + 10), (x + 5, y + 10), (x, y + 10 + fire_height)])
        pygame.draw.rect(surface, BLUE, (x - 25, y + 6, 50, 5))
        pygame.draw.polygon(surface, BLUE, [(x - 35, y + 5), (x, y - 16), (x + 35, y + 5)])
        pygame.draw.polygon(surface, CYAN, [(x - 12, y + 15), (x, y - 36), (x + 12, y + 15)])
        pygame.draw.circle(surface, WHITE, (int(x), int(y - 10)), 4)
        pygame.draw.polygon(surface, WHITE, [(x - 12, y + 15), (x, y - 36), (x + 12, y + 15)], 2)

        if self.shield_timer > 0:
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), 50, 2)

    def draw_icon(self, surface: pygame.Surface, x: float, y: float, scale: float = 0.45) -> None:
        pygame.draw.polygon(surface, ORANGE, [(x - 4 * scale, y + 8 * scale), (x + 4 * scale, y + 8 * scale), (x, y + 20 * scale)])
        pygame.draw.rect(surface, BLUE, (x - 22 * scale, y + 5 * scale, 44 * scale, 5 * scale))
        pygame.draw.polygon(surface, BLUE, [(x - 30 * scale, y + 5 * scale), (x, y - 12 * scale), (x + 30 * scale, y + 5 * scale)])
        pygame.draw.polygon(surface, CYAN, [(x - 10 * scale, y + 14 * scale), (x, y - 28 * scale), (x + 10 * scale, y + 14 * scale)])
        pygame.draw.polygon(surface, WHITE, [(x - 10 * scale, y + 14 * scale), (x, y - 28 * scale), (x + 10 * scale, y + 14 * scale)], 1)


class Drone(Ship):
    def __init__(self, parent: Player, side: int):
        super().__init__(parent.x + 40 * side, parent.y + 10, GREEN, hp=1, radius=10)
        self.parent = parent
        self.side = side
        self.shoot_timer = random.randint(0, 25)

    def update(self) -> List[Bullet]:
        self.x = self.parent.x + 40 * self.side
        self.y = self.parent.y + 10
        self.shoot_timer += 1
        if self.shoot_timer >= 20:
            self.shoot_timer = 0
            return [Bullet(self.x, self.y, -math.pi / 2, 12, GREEN, damage=6, radius=3)]
        return []

    def draw(self, surface: pygame.Surface) -> None:
        points = [(self.x, self.y - 10), (self.x - 8, self.y + 5), (self.x + 8, self.y + 5)]
        pygame.draw.polygon(surface, GREEN, points)
        pygame.draw.polygon(surface, WHITE, points, 1)


class Enemy(Ship):
    def __init__(self, x: float, y: float, hp: int = 30):
        super().__init__(x, y, PURPLE, hp=hp, radius=18)
        self.timer = random.randint(0, 150)

    def update(self, player_x: float, player_y: float) -> List[Bullet]:
        self.timer += 1
        self.x += math.sin(self.timer * 0.04) * 2.8
        self.x = max(20, min(WIDTH - 20, self.x))
        shots: List[Bullet] = []
        if self.timer % 150 == 0:
            angle = math.atan2(player_y - self.y, player_x - self.x)
            shots.append(Bullet(self.x, self.y, angle, 4.3, RED, damage=7, radius=4))
        return shots

    def draw(self, surface: pygame.Surface) -> None:
        points = [(self.x, self.y + 15), (self.x - 15, self.y - 10), (self.x, self.y - 5), (self.x + 15, self.y - 10)]
        pygame.draw.polygon(surface, PURPLE, points)
        pygame.draw.polygon(surface, WHITE, points, 1)


class Boss(Ship):
    def __init__(self, stage: int):
        hp = 1000 * stage
        super().__init__(WIDTH // 2, -120, RED, hp=hp, radius=82)
        self.stage = stage
        self.target_y = 150
        self.timer = 0
        self.pattern = 0
        self.pattern_timer = 0
        self.dying = False
        self.death_timer = 120

    def update(self, player_x: float, player_y: float) -> List[Bullet]:
        if self.hp <= 0:
            self.dying = True
            self.death_timer -= 1
            return []

        if self.y < self.target_y:
            self.y += 2

        self.timer += 1
        self.pattern_timer += 1
        if self.pattern_timer > 200:
            self.pattern = random.randint(0, 5)
            self.pattern_timer = 0

        bullets: List[Bullet] = []
        if self.pattern == 0 and self.timer % 5 == 0:
            angle = self.timer * 0.2
            bullets.append(Bullet(self.x, self.y, angle, 5, ORANGE, damage=8, radius=5))
        elif self.pattern == 1 and self.timer % 40 == 0:
            count = 15 + self.stage
            for i in range(count):
                bullets.append(Bullet(self.x, self.y, (i / count) * math.pi * 2, 4, PURPLE, damage=8, radius=5))
        elif self.pattern == 2 and self.timer % 10 == 0:
            angle = math.atan2(player_y - self.y, player_x - self.x)
            bullets.append(Bullet(self.x, self.y, angle, 7, RED, damage=10, radius=5))
        elif self.pattern == 3 and self.timer % 20 == 0:
            for spread in (-0.28, 0, 0.28):
                angle = math.atan2(player_y - self.y, player_x - self.x) + spread
                bullets.append(Bullet(self.x, self.y, angle, 6, GOLD, damage=9, radius=5))
        elif self.pattern == 4 and self.timer % 30 == 0:
            for i in range(-3, 4):
                bullets.append(Bullet(self.x + i * 18, self.y + 20, math.pi / 2, 5, ORANGE, damage=8, radius=5))
        elif self.pattern == 5 and self.timer % 16 == 0:
            angle_to_player = math.atan2(player_y - self.y, player_x - self.x)
            bullets.append(Bullet(self.x, self.y, angle_to_player + random.uniform(-0.2, 0.2), 8, CYAN, damage=9, radius=4))
        return bullets

    def draw(self, surface: pygame.Surface) -> None:
        if self.dying:
            return

        scale = min(self.stage * 12, 100)
        if self.stage % 3 == 1:
            body = [
                (self.x - 40 - scale, self.y - 20),
                (self.x + 40 + scale, self.y - 20),
                (self.x + 60 + scale, self.y + 20),
                (self.x, self.y + 60 + scale),
                (self.x - 60 - scale, self.y + 20),
            ]
            color = RED
        elif self.stage % 3 == 2:
            body = [
                (self.x, self.y - 30),
                (self.x + 70 + scale, self.y + 10),
                (self.x + 40 + scale, self.y + 60 + scale),
                (self.x - 40 - scale, self.y + 60 + scale),
                (self.x - 70 - scale, self.y + 10),
            ]
            color = PURPLE
        else:
            body = [
                (self.x - 80 - scale, self.y),
                (self.x, self.y - 40 - scale),
                (self.x + 80 + scale, self.y),
                (self.x + 20, self.y + 80),
                (self.x - 20, self.y + 80),
            ]
            color = ORANGE

        pygame.draw.polygon(surface, color, body)
        pygame.draw.polygon(surface, WHITE, body, 3)


# =========================
# Manajer Game
# =========================
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font_ui = pygame.font.SysFont("Consolas", 18, bold=True)
        self.font_big = pygame.font.SysFont("Consolas", 42, bold=True)
        self.font_mid = pygame.font.SysFont("Consolas", 28, bold=True)
        self.reset()

    def reset(self) -> None:
        self.player = Player(WIDTH // 2, GAME_HEIGHT - 90)
        self.wave = 1
        self.enemies: List[Enemy] = []
        self.items: List[DropItem] = []
        self.enemy_bullets: List[Bullet] = []
        self.player_bullets: List[Bullet] = []
        self.particles: List[ExplosionParticle] = []
        self.boss: Optional[Boss] = None
        self.game_over = False
        self.game_cleared = False
        self.spawn_wave_enemies()

    @property
    def stage(self) -> int:
        return min(((self.wave - 1) // 10) + 1, 10)

    @property
    def sub_wave(self) -> int:
        return ((self.wave - 1) % 10) + 1

    def spawn_wave_enemies(self) -> None:
        enemy_count = 6 + self.stage + self.sub_wave
        if self.sub_wave == 1:
            enemy_count += 1
        self.enemies = [
            Enemy(random.randint(50, WIDTH - 50), random.randint(40, 180), hp=28 + self.stage * 3)
            for _ in range(enemy_count)
        ]

    def create_explosion(self, x: float, y: float, amount: int = 12, color: Optional[Tuple[int, int, int]] = None) -> None:
        for _ in range(amount):
            self.particles.append(
                ExplosionParticle(
                    x + random.randint(-10, 10),
                    y + random.randint(-10, 10),
                    color,
                )
            )

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if self.game_over and event.key == pygame.K_r:
                    self.reset()
        return True

    def update_player(self) -> None:
        keys = pygame.key.get_pressed()
        self.player.move(keys)
        self.player.update()

        if keys[pygame.K_SPACE]:
            self.player_bullets.extend(self.player.shoot())

        for drone in self.player.drones:
            self.player_bullets.extend(drone.update())

    def update_items(self) -> None:
        for item in self.items[:]:
            item.update()
            if not item.alive:
                self.items.remove(item)
                continue

            if math.hypot(item.x - self.player.x, item.y - self.player.y) < 30:
                if item.item_type == "power":
                    self.player.power_level = min(10, self.player.power_level + 1)
                elif item.item_type == "shield":
                    self.player.shield_timer = 400
                elif item.item_type == "drone":
                    self.player.add_drone()
                elif item.item_type == "life":
                    self.player.lives += 1
                self.items.remove(item)

    def update_player_bullets(self) -> None:
        for bullet in self.player_bullets[:]:
            bullet.update()
            if not bullet.alive:
                self.player_bullets.remove(bullet)
                continue

            hit = False
            for enemy in self.enemies[:]:
                if enemy.collides_with_point(bullet.x, bullet.y, extra=10):
                    enemy.take_damage(bullet.damage)
                    hit = not isinstance(bullet, LaserBullet)
                    if not enemy.alive:
                        self.create_explosion(enemy.x, enemy.y, 10)
                        if random.random() < 0.35:
                            self.items.append(DropItem(enemy.x, enemy.y))
                        self.enemies.remove(enemy)
                    break

            if self.boss and not self.boss.dying and self.boss.collides_with_point(bullet.x, bullet.y, extra=30):
                self.boss.take_damage(bullet.damage)
                hit = not isinstance(bullet, LaserBullet)

            if hit and bullet in self.player_bullets:
                self.player_bullets.remove(bullet)

    def update_enemies_and_boss(self) -> None:
        if self.sub_wave == 10 and self.boss is None:
            self.enemies.clear()
            self.enemy_bullets.clear()
            self.boss = Boss(self.stage)

        if self.boss:
            self.enemy_bullets.extend(self.boss.update(self.player.x, self.player.y))
            if self.boss.dying:
                for _ in range(8):
                    self.particles.append(
                        ExplosionParticle(
                            self.boss.x + random.randint(-60, 60),
                            self.boss.y + random.randint(-60, 60),
                        )
                    )
                if self.boss.death_timer <= 0:
                    self.create_explosion(self.boss.x, self.boss.y, 45, ORANGE)
                    self.boss = None
                    self.wave += 1
                    self.enemy_bullets.clear()
                    self.player.shield_timer = 180
                    if self.wave > 100:
                        self.game_over = True
                        self.game_cleared = True
                    elif self.sub_wave != 10:
                        self.spawn_wave_enemies()
        else:
            for enemy in self.enemies:
                self.enemy_bullets.extend(enemy.update(self.player.x, self.player.y))

            if not self.enemies:
                self.wave += 1
                self.enemy_bullets.clear()
                if self.wave <= 100 and self.sub_wave != 10:
                    self.spawn_wave_enemies()

    def update_enemy_bullets(self) -> None:
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if not bullet.alive:
                self.enemy_bullets.remove(bullet)
                continue

            if self.player.shield_timer <= 0 and self.player.collides_with_point(bullet.x, bullet.y, extra=2):
                self.player.take_damage(bullet.damage)
                self.create_explosion(self.player.x, self.player.y, 6, CYAN)
                self.enemy_bullets.remove(bullet)
                if not self.player.alive:
                    if self.player.lives > 0:
                        self.player.lives -= 1
                        self.player.alive = True
                        self.player.respawn()
                        self.enemy_bullets.clear()
                    else:
                        self.game_over = True
                        self.game_cleared = False

    def update_particles(self) -> None:
        for particle in self.particles[:]:
            particle.update()
            if not particle.alive:
                self.particles.remove(particle)

    def update(self) -> None:
        if self.game_over:
            self.update_particles()
            return
        self.update_player()
        self.update_items()
        self.update_player_bullets()
        self.update_enemies_and_boss()
        self.update_enemy_bullets()
        self.update_particles()

    def draw_background(self) -> None:
        self.screen.fill(BLACK)
        for i in range(35):
            sx = (i * 37 + pygame.time.get_ticks() // 12) % WIDTH
            sy = (i * 73 + pygame.time.get_ticks() // 18) % GAME_HEIGHT
            self.screen.set_at((sx, sy), WHITE)

    def draw_ui(self) -> None:
        pygame.draw.rect(self.screen, DARK_GRAY, (0, GAME_HEIGHT, WIDTH, UI_HEIGHT))
        pygame.draw.rect(self.screen, (100, 0, 0), (20, HEIGHT - 45, 170, 22))
        pygame.draw.rect(self.screen, GREEN, (20, HEIGHT - 45, int(170 * (self.player.hp / self.player.max_hp)), 22))
        hp_text = self.font_ui.render("HP", True, WHITE)
        self.screen.blit(hp_text, (22, HEIGHT - 68))

        for i in range(self.player.lives):
            self.player.draw_icon(self.screen, 235 + i * 34, HEIGHT - 30, 0.38)

        info_text = self.font_ui.render(
            f"STAGE: {self.stage}/10   WAVE: {self.sub_wave}/10   POWER: {min(self.player.power_level, 10)}/10",
            True,
            WHITE,
        )
        self.screen.blit(info_text, (330, HEIGHT - 43))

        title_text = self.font_ui.render(TITLE, True, CYAN)
        self.screen.blit(title_text, (20, 10))

        if self.boss and not self.boss.dying:
            pygame.draw.rect(self.screen, (50, 0, 0), (WIDTH // 2 - 200, 42, 400, 15))
            pygame.draw.rect(
                self.screen,
                RED,
                (WIDTH // 2 - 200, 42, int(400 * (self.boss.hp / self.boss.max_hp)), 15),
            )
            boss_text = self.font_ui.render("CORE HP", True, WHITE)
            self.screen.blit(boss_text, (WIDTH // 2 - 198, 20))

    def draw(self) -> None:
        self.draw_background()

        for item in self.items:
            item.draw(self.screen, self.font_ui)

        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)

        for bullet in self.player_bullets:
            bullet.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        if self.boss:
            self.boss.draw(self.screen)

        for drone in self.player.drones:
            drone.draw(self.screen)

        if not self.game_over:
            self.player.draw(self.screen)

        for particle in self.particles:
            particle.draw(self.screen)

        self.draw_ui()

        if self.game_over:
            message = "MISSION ACCOMPLISHED" if self.game_cleared else "MISSION FAILED"
            color = GOLD if self.game_cleared else RED
            msg = self.font_big.render(message, True, color)
            tip = self.font_mid.render("Press R to Restart", True, WHITE)
            controls = self.font_ui.render("Move: Arrow / WASD   Shoot: SPACE   Exit: ESC", True, WHITE)
            self.screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 40))
            self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, HEIGHT // 2 + 20))
            self.screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, HEIGHT // 2 + 60))

        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()