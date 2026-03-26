import math
import random
import sys
import pygame

# =========================
# Konstanta dan Konfigurasi
# =========================
WIDTH, HEIGHT = 800, 600
FPS = 60
TITLE = "Tank Battle"

HUD_HEIGHT = 60            # area judul + kontrol di atas
BOTTOM_INFO_HEIGHT = 40    # area info HP di bawah
ARENA_TOP = HUD_HEIGHT
ARENA_BOTTOM = HEIGHT - BOTTOM_INFO_HEIGHT

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 100, 255)
RED = (255, 50, 50)
GREEN = (34, 139, 34)
GRAY = (100, 100, 100)
LIGHT_GRAY = (140, 140, 140)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 220, 255)

TANK_SIZE = 40
TANK_RADIUS = 22
MAX_HP = 100


# =========================
# Kelas Dasar PBO
# =========================
class GameObject:
    """Kelas dasar untuk semua objek game."""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.alive = True

    def update(self):
        pass

    def draw(self, surface):
        pass


class Bullet(GameObject):
    """Peluru dasar. Mewarisi GameObject."""

    def __init__(self, x, y, angle, color, speed=10, damage=10, radius=4):
        super().__init__(x, y, color)
        self.angle = angle
        self.speed = speed
        self.damage = damage
        self.radius = radius

    def update(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        if (
            self.x < -10
            or self.x > WIDTH + 10
            or self.y < ARENA_TOP - 10
            or self.y > ARENA_BOTTOM + 10
        ):
            self.alive = False

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 1)


class FastBullet(Bullet):
    """Peluru turunan untuk bot agar contoh inheritance lebih jelas."""

    def __init__(self, x, y, angle, color):
        super().__init__(x, y, angle, color, speed=11, damage=10, radius=4)


class ExplosionParticle(GameObject):
    """Efek ledakan. Tetap object terpisah agar struktur game rapi."""

    def __init__(self, x, y, color):
        super().__init__(x, y, color)
        self.vx = random.uniform(-3.5, 3.5)
        self.vy = random.uniform(-3.5, 3.5)
        self.size = random.randint(2, 5)
        self.life = random.randint(18, 35)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.alive = False

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)


class TankBase(GameObject):
    """Kelas dasar tank. Player dan bot mewarisi dari kelas ini."""

    def __init__(self, x, y, color):
        super().__init__(x, y, color)
        self.angle = 0.0
        self.speed = 3.0
        self.hp = MAX_HP
        self.max_hp = MAX_HP
        self.cooldown = 0
        self.bullets = []
        self.body_size = TANK_SIZE
        self.radius = TANK_RADIUS

    def rotate(self, amount):
        self.angle += amount

    def move(self, direction):
        self.x += math.cos(self.angle) * self.speed * direction
        self.y += math.sin(self.angle) * self.speed * direction
        self.keep_in_bounds()

    def keep_in_bounds(self):
        margin_x = self.radius
        # tambahan jarak atas supaya tank + barrel + HP bar tidak menutupi tulisan HUD
        top_margin = ARENA_TOP + 40
        bottom_margin = ARENA_BOTTOM - self.radius
        self.x = max(margin_x, min(WIDTH - margin_x, self.x))
        self.y = max(top_margin, min(bottom_margin, self.y))

    def update_cooldown(self):
        if self.cooldown > 0:
            self.cooldown -= 1

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def shoot(self):
        if self.cooldown == 0:
            bullet = self.create_bullet()
            self.bullets.append(bullet)
            self.cooldown = 20

    def create_bullet(self):
        muzzle_x = self.x + math.cos(self.angle) * 28
        muzzle_y = self.y + math.sin(self.angle) * 28
        return Bullet(muzzle_x, muzzle_y, self.angle, YELLOW)

    def get_rect(self):
        rect = pygame.Rect(0, 0, self.body_size, self.body_size)
        rect.center = (self.x, self.y)
        return rect

    def draw_hp_bar(self, surface, hp_color):
        bar_width = 42
        bar_x = self.x - bar_width / 2
        bar_y = self.y - 32
        pygame.draw.rect(surface, BLACK, (bar_x - 1, bar_y - 1, bar_width + 2, 8))
        pygame.draw.rect(surface, LIGHT_GRAY, (bar_x, bar_y, bar_width, 6))
        current_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surface, hp_color, (bar_x, bar_y, current_width, 6))

    def draw(self, surface):
        rect = self.get_rect()
        pygame.draw.rect(surface, self.color, rect, border_radius=6)

        end_x = self.x + math.cos(self.angle) * 30
        end_y = self.y + math.sin(self.angle) * 30
        pygame.draw.line(surface, WHITE, (self.x, self.y), (end_x, end_y), 6)

        wheel_width = 8
        wheel_height = 30
        pygame.draw.rect(surface, BLACK, (self.x - 24, self.y - 15, wheel_width, wheel_height), border_radius=3)
        pygame.draw.rect(surface, BLACK, (self.x + 16, self.y - 15, wheel_width, wheel_height), border_radius=3)


class PlayerTank(TankBase):
    def __init__(self, x, y, color):
        super().__init__(x, y, color)
        self.speed = 3.2

    def handle_input(self, keys):
        if keys[pygame.K_LEFT]:
            self.rotate(-0.05)
        if keys[pygame.K_RIGHT]:
            self.rotate(0.05)
        if keys[pygame.K_w]:
            self.move(1)
        if keys[pygame.K_s]:
            self.move(-1)
        if keys[pygame.K_SPACE]:
            self.shoot()

    def draw(self, surface):
        super().draw(surface)
        pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), 6)
        self.draw_hp_bar(surface, GREEN)


class BotTank(TankBase):
    def __init__(self, x, y, color):
        super().__init__(x, y, color)
        self.speed = 2.2
        self.ai_timer = 0
        self.strafe_direction = random.choice([-1, 1])

    def create_bullet(self):
        muzzle_x = self.x + math.cos(self.angle) * 28
        muzzle_y = self.y + math.sin(self.angle) * 28
        return FastBullet(muzzle_x, muzzle_y, self.angle, ORANGE)

    def update_ai(self, target):
        dx = target.x - self.x
        dy = target.y - self.y
        target_angle = math.atan2(dy, dx)
        angle_diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi

        if angle_diff > 0.03:
            self.rotate(0.03)
        elif angle_diff < -0.03:
            self.rotate(-0.03)

        distance = math.hypot(dx, dy)
        self.ai_timer += 1
        if self.ai_timer % 120 == 0:
            self.strafe_direction *= -1

        if distance > 220:
            self.move(1)
        elif distance < 150:
            self.move(-0.7)
        else:
            offset_angle = self.angle + math.pi / 2 * self.strafe_direction
            self.x += math.cos(offset_angle) * 1.3
            self.y += math.sin(offset_angle) * 1.3
            self.keep_in_bounds()

        if distance < 420 and abs(angle_diff) < 0.18 and random.random() < 0.04:
            self.shoot()

    def draw(self, surface):
        super().draw(surface)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), 6)
        self.draw_hp_bar(surface, RED)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.reset()

    def reset(self):
        center_y = (ARENA_TOP + ARENA_BOTTOM) // 2
        self.player = PlayerTank(100, center_y, BLUE)
        self.bot = BotTank(WIDTH - 100, center_y, RED)
        self.game_over = False
        self.winner = ""
        self.particles = []

    def create_explosion(self, x, y, count=18):
        colors = [YELLOW, ORANGE, RED, WHITE]
        for _ in range(count):
            self.particles.append(ExplosionParticle(x, y, random.choice(colors)))

    def handle_bullets(self, shooter, target):
        for bullet in shooter.bullets[:]:
            bullet.update()

            if math.hypot(bullet.x - target.x, bullet.y - target.y) < target.radius:
                target.take_damage(bullet.damage)
                self.create_explosion(bullet.x, bullet.y, 8)
                shooter.bullets.remove(bullet)
                continue

            if not bullet.alive and bullet in shooter.bullets:
                shooter.bullets.remove(bullet)

    def update_particles(self):
        for particle in self.particles[:]:
            particle.update()
            if not particle.alive:
                self.particles.remove(particle)

    def update(self):
        self.update_particles()
        if self.game_over:
            return

        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.bot.update_ai(self.player)

        self.player.update_cooldown()
        self.bot.update_cooldown()

        self.handle_bullets(self.player, self.bot)
        self.handle_bullets(self.bot, self.player)

        if self.player.hp <= 0:
            self.player.alive = False
            self.game_over = True
            self.winner = "BOT MENANG!"
            self.create_explosion(self.player.x, self.player.y, 30)
        elif self.bot.hp <= 0:
            self.bot.alive = False
            self.game_over = True
            self.winner = "KAMU MENANG!"
            self.create_explosion(self.bot.x, self.bot.y, 30)

    def draw_background(self):
        self.screen.fill(GRAY)

        # area arena saja, supaya grid tidak masuk ke HUD
        for x in range(0, WIDTH, 50):
            pygame.draw.line(self.screen, (90, 90, 90), (x, ARENA_TOP), (x, ARENA_BOTTOM))
        for y in range(ARENA_TOP, ARENA_BOTTOM + 1, 50):
            pygame.draw.line(self.screen, (90, 90, 90), (0, y), (WIDTH, y))

        # HUD atas
        pygame.draw.rect(self.screen, (120, 120, 120), (0, 0, WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, LIGHT_GRAY, (0, HUD_HEIGHT), (WIDTH, HUD_HEIGHT), 2)

        title_surface = self.small_font.render(TITLE, True, WHITE)
        control_surface = self.small_font.render(
            "LEFT/RIGHT: Putar | W/S: Maju-Mundur | SPACE: Tembak | R: Restart",
            True,
            WHITE,
        )
        self.screen.blit(title_surface, (15, 10))
        self.screen.blit(control_surface, (180, 10))

        # panel bawah untuk info HP
        pygame.draw.rect(self.screen, (110, 110, 110), (0, ARENA_BOTTOM, WIDTH, BOTTOM_INFO_HEIGHT))
        pygame.draw.line(self.screen, LIGHT_GRAY, (0, ARENA_BOTTOM), (WIDTH, ARENA_BOTTOM), 2)

    def draw_hud(self):
        player_text = self.small_font.render(f"PLAYER HP: {self.player.hp}", True, WHITE)
        bot_text = self.small_font.render(f"BOT HP: {self.bot.hp}", True, WHITE)
        self.screen.blit(player_text, (20, HEIGHT - 28))
        self.screen.blit(bot_text, (WIDTH - 140, HEIGHT - 28))

    def draw(self):
        self.draw_background()

        if self.player.alive:
            self.player.draw(self.screen)
        if self.bot.alive:
            self.bot.draw(self.screen)

        for bullet in self.player.bullets + self.bot.bullets:
            bullet.draw(self.screen)

        for particle in self.particles:
            particle.draw(self.screen)

        self.draw_hud()

        if self.game_over:
            txt = self.font.render(f"{self.winner} - Tekan R untuk main lagi", True, WHITE)
            txt_rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            box = txt_rect.inflate(30, 20)
            pygame.draw.rect(self.screen, BLACK, box, border_radius=10)
            pygame.draw.rect(self.screen, WHITE, box, 2, border_radius=10)
            self.screen.blit(txt, txt_rect)

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r and self.game_over:
                        self.reset()

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()