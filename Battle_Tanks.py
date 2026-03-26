import pygame
import random
import sys
import math

# Inisialisasi
pygame.init()

# Konstanta
WIDTH, HEIGHT = 800, 600
FPS = 60

# Warna
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 100, 255)
RED = (255, 50, 50)
GREEN = (34, 139, 34)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tank Battle: Player vs Bot")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24, bold=True)

class Bullet:
    def __init__(self, x, y, angle, color):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 10
        self.color = color
        self.radius = 4

    def move(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class Tank:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.angle = 0
        self.speed = 3
        self.hp = 100
        self.bullets = []
        self.cooldown = 0

    def draw(self):
        # Gambar badan tank
        rect = pygame.Rect(0, 0, 40, 40)
        rect.center = (self.x, self.y)
        
        # Rotasi visual sederhana (gambar meriam)
        end_x = self.x + math.cos(self.angle) * 30
        end_y = self.y + math.sin(self.angle) * 30
        
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.line(screen, WHITE, (self.x, self.y), (end_x, end_y), 5)
        
        # Draw HP Bar
        pygame.draw.rect(screen, GRAY, (self.x - 20, self.y - 30, 40, 5))
        pygame.draw.rect(screen, GREEN if self.color == BLUE else RED, (self.x - 20, self.y - 30, int(40 * (self.hp/100)), 5))

    def shoot(self):
        if self.cooldown == 0:
            self.bullets.append(Bullet(self.x, self.y, self.angle, YELLOW))
            self.cooldown = 20

class Game:
    def __init__(self):
        self.player = Tank(100, HEIGHT//2, BLUE)
        self.bot = Tank(WIDTH - 100, HEIGHT//2, RED)
        self.game_over = False
        self.winner = ""

    def update(self):
        if self.game_over: return

        # 1. Kontrol Player
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: self.angle_move(self.player, -0.05)
        if keys[pygame.K_RIGHT]: self.angle_move(self.player, 0.05)
        if keys[pygame.K_w]: self.move_tank(self.player, 1)
        if keys[pygame.K_s]: self.move_tank(self.player, -1)
        if keys[pygame.K_SPACE]: self.player.shoot()

        # 2. Logika Bot (AI Sederhana)
        dx = self.player.x - self.bot.x
        dy = self.player.y - self.bot.y
        target_angle = math.atan2(dy, dx)
        
        # Bot memutar meriam ke arah player
        if self.bot.angle < target_angle: self.bot.angle += 0.03
        else: self.bot.angle -= 0.03
        
        # Bot mendekat jika jauh
        dist = math.hypot(dx, dy)
        if dist > 200:
            self.bot.x += math.cos(target_angle) * 2
            self.bot.y += math.sin(target_angle) * 2
        
        # Bot menembak jika player dalam jangkauan
        if dist < 400 and random.random() < 0.02:
            self.bot.shoot()

        # 3. Update Peluru & Cek Hitbox
        self.handle_bullets(self.player, self.bot)
        self.handle_bullets(self.bot, self.player)

        # 4. Cooldown
        if self.player.cooldown > 0: self.player.cooldown -= 1
        if self.bot.cooldown > 0: self.bot.cooldown -= 1

        # 5. Cek Menang
        if self.player.hp <= 0:
            self.game_over = True
            self.winner = "BOT MENANG!"
        elif self.bot.hp <= 0:
            self.game_over = True
            self.winner = "KAMU MENANG!"

    def angle_move(self, tank, val):
        tank.angle += val

    def move_tank(self, tank, dir):
        tank.x += math.cos(tank.angle) * tank.speed * dir
        tank.y += math.sin(tank.angle) * tank.speed * dir
        # Boundary
        tank.x = max(20, min(WIDTH-20, tank.x))
        tank.y = max(20, min(HEIGHT-20, tank.y))

    def handle_bullets(self, shooter, target):
        for b in shooter.bullets[:]:
            b.move()
            if math.hypot(b.x - target.x, b.y - target.y) < 25:
                target.hp -= 10
                shooter.bullets.remove(b)
            elif b.x < 0 or b.x > WIDTH or b.y < 0 or b.y > HEIGHT:
                shooter.bullets.remove(b)

    def draw(self):
        screen.fill(GRAY) # Lantai semen/pabrik
        # Gambar grid biar keren
        for i in range(0, WIDTH, 50): pygame.draw.line(screen, (90,90,90), (i,0), (i,HEIGHT))
        for i in range(0, HEIGHT, 50): pygame.draw.line(screen, (90,90,90), (0,i), (WIDTH,i))

        self.player.draw()
        self.bot.draw()

        for b in self.player.bullets + self.bot.bullets:
            b.draw()

        if self.game_over:
            txt = font.render(f"{self.winner} - Tekan R untuk main lagi", True, WHITE)
            screen.blit(txt, (WIDTH//2 - 200, HEIGHT//2))

def main():
    game = Game()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and game.game_over:
                game = Game()

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()