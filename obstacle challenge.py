import pygame
import random
import sys

# Inisialisasi Pygame
pygame.init()

# Konstanta
WIDTH, HEIGHT = 800, 600
PLAYER_SIZE = 40
OBSTACLE_WIDTH = 80
OBSTACLE_HEIGHT = 30
OBSTACLE_GAP = 150
PLAYER_SPEED = 8
OBSTACLE_SPEED = 5
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 50)

# Setup layar
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Obstacle Challenge")
clock = pygame.time.Clock()

# Font
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

class Player:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = WIDTH // 2 - PLAYER_SIZE // 2
        self.y = HEIGHT - 100
        self.width = PLAYER_SIZE
        self.height = PLAYER_SIZE
        self.speed = PLAYER_SPEED

    def draw(self):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
        # Tambahkan detail mata
        pygame.draw.circle(screen, WHITE, (self.x + 10, self.y + 10), 6)
        pygame.draw.circle(screen, WHITE, (self.x + self.width - 10, self.y + 10), 6)
        pygame.draw.circle(screen, BLACK, (self.x + 10, self.y + 10), 3)
        pygame.draw.circle(screen, BLACK, (self.x + self.width - 10, self.y + 10), 3)

    def move(self, keys):
        if keys[pygame.K_a] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_d] and self.x < WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_w] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_s] and self.y < HEIGHT - self.height:
            self.y += self.speed

class Obstacle:
    def __init__(self, x, y, width, height, speed):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = speed
        self.passed = False
        # Variasi warna obstacle
        self.color = (random.randint(150, 255), random.randint(50, 150), random.randint(50, 150))

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Tambahkan pola di obstacle
        pygame.draw.rect(screen, YELLOW, (self.x + 5, self.y + 5, self.width - 10, 5))

    def move(self):
        self.y += self.speed

    def collide(self, player):
        return (self.x < player.x + player.width and
                self.x + self.width > player.x and
                self.y < player.y + player.height and
                self.y + self.height > player.y)

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.player = Player()
        self.obstacles = []
        self.score = 0
        self.high_score = 0
        self.game_over = False
        self.obstacle_timer = 0
        self.obstacle_frequency = 45  # Lebih sering muncul obstacle

    def generate_obstacle(self):
        # Buat obstacle dengan pola yang menantang
        pattern = random.randint(1, 4)

        if pattern == 1:  # Single obstacle
            x = random.randint(0, WIDTH - OBSTACLE_WIDTH)
            self.obstacles.append(Obstacle(x, -OBSTACLE_HEIGHT, OBSTACLE_WIDTH, OBSTACLE_HEIGHT, OBSTACLE_SPEED))

        elif pattern == 2:  # Dua obstacle berdampingan dengan celah
            gap_pos = random.randint(100, WIDTH - 100)
            gap_width = random.randint(60, 100)

            # Obstacle kiri
            self.obstacles.append(Obstacle(0, -OBSTACLE_HEIGHT, gap_pos, OBSTACLE_HEIGHT, OBSTACLE_SPEED))
            # Obstacle kanan
            self.obstacles.append(Obstacle(gap_pos + gap_width, -OBSTACLE_HEIGHT,
                                          WIDTH - (gap_pos + gap_width), OBSTACLE_HEIGHT, OBSTACLE_SPEED))

        elif pattern == 3:  # Obstacle bergerak horizontal
            obstacle = Obstacle(random.randint(0, WIDTH - OBSTACLE_WIDTH), -OBSTACLE_HEIGHT,
                               OBSTACLE_WIDTH, OBSTACLE_HEIGHT, OBSTACLE_SPEED)
            obstacle.speed_x = random.choice([-3, -2, 2, 3])
            self.obstacles.append(obstacle)

        elif pattern == 4:  # Obstacle kecil tapi banyak
            for i in range(3):
                width = random.randint(40, 70)
                x = random.randint(0, WIDTH - width)
                speed = OBSTACLE_SPEED + random.randint(0, 2)
                self.obstacles.append(Obstacle(x, -OBSTACLE_HEIGHT - (i * 30), width, OBSTACLE_HEIGHT, speed))

    def update(self):
        if self.game_over:
            return

        # Generate obstacle baru
        self.obstacle_timer += 1
        if self.obstacle_timer >= self.obstacle_frequency:
            self.generate_obstacle()
            self.obstacle_timer = 0
            # Tingkatkan frekuensi obstacle seiring waktu
            self.obstacle_frequency = max(20, self.obstacle_frequency - 1)

        # Update player
        keys = pygame.key.get_pressed()
        self.player.move(keys)

        # Update obstacles dan cek tabrakan
        for obstacle in self.obstacles[:]:
            # Untuk obstacle yang bergerak horizontal
            if hasattr(obstacle, 'speed_x'):
                obstacle.x += obstacle.speed_x
                if obstacle.x <= 0 or obstacle.x >= WIDTH - obstacle.width:
                    obstacle.speed_x *= -1

            obstacle.move()

            # Cek tabrakan
            if obstacle.collide(self.player):
                self.game_over = True
                self.high_score = max(self.high_score, self.score)
                return

            # Cek jika player berhasil melewati obstacle
            if not obstacle.passed and obstacle.y > self.player.y + self.player.height:
                obstacle.passed = True
                self.score += 10

            # Hapus obstacle yang sudah keluar layar
            if obstacle.y > HEIGHT:
                self.obstacles.remove(obstacle)

    def draw(self):
        # Background gradient
        for y in range(HEIGHT):
            color_value = 50 + int(100 * y / HEIGHT)
            pygame.draw.line(screen, (color_value, color_value, color_value + 50), (0, y), (WIDTH, y))

        # Gambar semua obstacle
        for obstacle in self.obstacles:
            obstacle.draw()

        # Gambar player
        self.player.draw()

        # Gambar score
        score_text = font.render(f"Score: {self.score}", True, YELLOW)
        high_score_text = font.render(f"High Score: {self.high_score}", True, GREEN)
        screen.blit(score_text, (10, 10))
        screen.blit(high_score_text, (10, 50))

        # Gambar game over screen
        if self.game_over:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            # Game over text
            game_over_text = big_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))

            # Score text
            final_score_text = font.render(f"Final Score: {self.score}", True, YELLOW)
            screen.blit(final_score_text, (WIDTH//2 - final_score_text.get_width()//2, HEIGHT//2 - 30))

            # High score text
            high_score_final = font.render(f"High Score: {self.high_score}", True, GREEN)
            screen.blit(high_score_final, (WIDTH//2 - high_score_final.get_width()//2, HEIGHT//2 + 10))

            # Retry instruction
            retry_text = font.render("Press ENTER to Retry", True, WHITE)
            screen.blit(retry_text, (WIDTH//2 - retry_text.get_width()//2, HEIGHT//2 + 80))

            # Quit instruction
            quit_text = font.render("Press ESC to Quit", True, WHITE)
            screen.blit(quit_text, (WIDTH//2 - quit_text.get_width()//2, HEIGHT//2 + 120))

def main():
    game = Game()
    running = True

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if game.game_over and event.key == pygame.K_RETURN:
                    game.reset()

        # Update game
        game.update()

        # Draw everything
        game.draw()

        # Update display
        pygame.display.flip()

        # Control frame rate
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()