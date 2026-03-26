import pygame
import random
import sys

pygame.init()

# Konstanta
WIDTH, HEIGHT = 800, 600
BALL_RADIUS = 15
GOAL_WIDTH, GOAL_HEIGHT = 200, 50
TARGET_X = WIDTH // 2 - GOAL_WIDTH // 2
TARGET_Y = 20
FPS = 60

# Warna
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRASS_GREEN = (34, 139, 34)
BALL_WHITE = (240, 240, 240)
RED_TEAM = (220, 20, 60)
NET_COLOR = (200, 200, 200)
GOLD = (255, 215, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sharp Shooter: Football Edition")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30, bold=True)

class Defender:
    def __init__(self, y_pos, speed):
        self.width = 70
        self.height = 20
        self.x = random.randint(0, WIDTH - self.width)
        self.y = y_pos
        self.speed = speed
        self.direction = random.choice([-1, 1])

    def move(self):
        self.x += self.speed * self.direction
        if self.x <= 0 or self.x >= WIDTH - self.width:
            self.direction *= -1

    def draw(self):
        pygame.draw.rect(screen, RED_TEAM, (self.x, self.y, self.width, self.height), border_radius=5)
        pygame.draw.line(screen, WHITE, (self.x + 35, self.y + 5), (self.x + 35, self.y + 15), 2)

class FootballGame:
    def __init__(self):
        self.reset_ball()
        self.defenders = [
            Defender(150, 4),
            Defender(250, 6),
            Defender(350, 5)
        ]
        self.score = 0
        self.lives = 3
        self.game_over = False

    def reset_ball(self):
        self.ball_x = WIDTH // 2
        self.ball_y = HEIGHT - 50
        self.is_shooting = False
        self.ball_speed_y = -5

        self.ball_speed_x = -5
        self.gravity = 0.4
        self.curve = 0
        self.power = 0
        self.charging = False

        # 🔥 TAMBAHAN
        self.stopped = False

    # AUTO AIM
    def apply_auto_aim(self, x, y, speed_x):
        goal_center = TARGET_X + GOAL_WIDTH // 2
        dx = goal_center - x
        correction = dx * 0.01
        return speed_x + correction

    def bezier(self, t, p0, p1, p2):
        return (
            (1 - t) ** 2 * p0 +
            2 * (1 - t) * t * p1 +
            t ** 2 * p2
        )

    def shoot(self):
        if not self.is_shooting:
            self.is_shooting = True

            min_power = 10
            effective_power = max(self.power, min_power)

            self.ball_speed_y = -(8 + effective_power * 0.5)
            self.ball_speed_x = self.curve * 5

    def update(self):
        if self.game_over:
            return

        if self.is_shooting:

            self.ball_speed_x = self.apply_auto_aim(
                self.ball_x, self.ball_y, self.ball_speed_x
            )

            self.ball_y += self.ball_speed_y
            self.ball_x += self.ball_speed_x

            # 🔥 FISIKA BARU (ANTI JATUH + BISA BERHENTI)
            self.ball_speed_y += self.gravity * 0.2
            self.ball_speed_x *= 0.98
            self.ball_speed_y *= 0.99

            # 🔥 DETEKSI BERHENTI
            if abs(self.ball_speed_y) < 0.5 and abs(self.ball_speed_x) < 0.5:
                self.stopped = True

            # 🔥 GAGAL KARENA TENAGA HABIS
            if self.stopped:
                self.lives -= 1
                self.reset_ball()
                return

            # Cek Goal
            if TARGET_Y < self.ball_y < TARGET_Y + GOAL_HEIGHT:
                if TARGET_X < self.ball_x < TARGET_X + GOAL_WIDTH:
                    self.score += 1
                    self.reset_ball()
                    for d in self.defenders:
                        d.speed += 0.3

            # 🔥 BATAS ATAS (tidak keluar layar)
            if self.ball_y < 0:
                self.ball_y = 0
                self.ball_speed_y *= -0.3

        for d in self.defenders:
            d.move()
            if (d.x < self.ball_x < d.x + d.width) and (d.y < self.ball_y < d.y + d.height):
                self.lives -= 1
                self.reset_ball()

        if self.lives <= 0:
            self.game_over = True

    def draw_trajectory(self):
        if not self.is_shooting and not self.game_over:

            start_x = self.ball_x
            start_y = self.ball_y

            end_x = TARGET_X + GOAL_WIDTH // 2
            end_y = TARGET_Y + GOAL_HEIGHT // 2

            control_x = (start_x + end_x) // 2 + (self.curve * 100)
            control_y = start_y - (150 + self.power)

            for i in range(30):
                t = i / 30

                x = self.bezier(t, start_x, control_x, end_x)
                y = self.bezier(t, start_y, control_y, end_y)

                if TARGET_X < x < TARGET_X + GOAL_WIDTH and \
                   TARGET_Y < y < TARGET_Y + GOAL_HEIGHT:
                    color = GOLD
                else:
                    color = WHITE

                pygame.draw.circle(screen, color, (int(x), int(y)), 4)

    def draw(self):
        screen.fill(GRASS_GREEN)

        pygame.draw.rect(screen, NET_COLOR, (TARGET_X, TARGET_Y, GOAL_WIDTH, GOAL_HEIGHT), 3)
        for i in range(TARGET_X, TARGET_X + GOAL_WIDTH, 20):
            pygame.draw.line(screen, NET_COLOR, (i, TARGET_Y), (i, TARGET_Y + GOAL_HEIGHT), 1)

        for d in self.defenders:
            d.draw()

        self.draw_trajectory()

        color = GOLD if self.is_shooting else BALL_WHITE
        pygame.draw.circle(screen, color, (int(self.ball_x), int(self.ball_y)), BALL_RADIUS)
        pygame.draw.circle(screen, BLACK, (int(self.ball_x), int(self.ball_y)), BALL_RADIUS, 2)

        if not self.is_shooting and not self.game_over:
            pygame.draw.rect(screen, WHITE, (WIDTH//2 - 100, HEIGHT - 40, 200, 10), 2)
            pygame.draw.rect(screen, GOLD, (WIDTH//2 - 100, HEIGHT - 40, self.power * 2, 10))

        score_txt = font.render(f"GOALS: {self.score}", True, WHITE)
        lives_txt = font.render(f"LIVES: {self.lives}", True, WHITE)
        screen.blit(score_txt, (20, 20))
        screen.blit(lives_txt, (WIDTH - 150, 20))

        if not self.is_shooting and not self.game_over:
            instr = font.render("Hold SPACE (power) + Arrow (aim)", True, WHITE)
            screen.blit(instr, (WIDTH//2 - instr.get_width()//2, HEIGHT - 80))

        if self.game_over:
            over_txt = font.render("GAME OVER! Press ENTER", True, WHITE)
            screen.blit(over_txt, (WIDTH//2 - over_txt.get_width()//2, HEIGHT//2))

def main():
    game = FootballGame()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.charging = True

                if event.key == pygame.K_RETURN and game.game_over:
                    game = FootballGame()

                if event.key == pygame.K_ESCAPE:
                    running = False

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE:
                    game.shoot()
                    game.charging = False
                    game.power = 0

        keys = pygame.key.get_pressed()

        if not game.is_shooting and not game.game_over:
            if keys[pygame.K_LEFT] and game.ball_x > 20:
                game.ball_x -= 7
            if keys[pygame.K_RIGHT] and game.ball_x < WIDTH - 20:
                game.ball_x += 7

        if game.charging:
            game.power += 0.5
            if game.power > 100:
                game.power = 100

        if not game.is_shooting:
            if keys[pygame.K_LEFT]:
                game.curve = -1
            elif keys[pygame.K_RIGHT]:
                game.curve = 1
            else:
                game.curve = 0

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()