import pygame
import sys
import random

# Inisialisasi
pygame.init()

# Konstanta
TILE_SIZE = 30
FPS = 60

# Warna
BLACK = (5, 5, 10)
WHITE = (255, 255, 255)
WALL_COLOR = (0, 100, 255)   # Biru Neon
PLAYER_COLOR = (255, 255, 0) # Kuning
ENEMY_COLOR = (255, 50, 150)  # Pink Neon
DOT_COLOR = (0, 255, 200)

# Ukuran Map (Harus Ganjil agar algoritma labirin bekerja dengan baik)
COLS = 21
ROWS = 15

WIDTH = COLS * TILE_SIZE
HEIGHT = (ROWS * TILE_SIZE) + 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cyber Maze: Random Shift")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Consolas", 18, bold=True)

def generate_random_maze(cols, rows):
    """Membuat labirin acak menggunakan algoritma Simple Random Walk/DFS"""
    maze = [["1" for _ in range(cols)] for _ in range(rows)]
    
    def walk(x, y):
        maze[y][x] = "0"
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x + dx*2, y + dy*2
            if 0 < nx < cols-1 and 0 < ny < rows-1 and maze[ny][nx] == "1":
                maze[ny-dy][nx-dx] = "0"
                walk(nx, ny)

    walk(1, 1)
    
    # Tempatkan Player dan Enemy
    maze[1][1] = "P"
    for _ in range(5):
        ex, ey = random.randrange(1, cols-1), random.randrange(1, rows-1)
        while maze[ey][ex] != "0":
            ex, ey = random.randrange(1, cols-1), random.randrange(1, rows-1)
        maze[ey][ex] = "E"
    
    return ["".join(row) for row in maze]

class Entity:
    def __init__(self, x, y, color, is_enemy=False):
        self.rect = pygame.Rect(x * TILE_SIZE + 6, y * TILE_SIZE + 6, TILE_SIZE - 12, TILE_SIZE - 12)
        self.color = color
        self.is_enemy = is_enemy
        self.vel = 2 if is_enemy else 3
        self.dir = random.choice([(0,1), (0,-1), (1,0), (-1,0)])
        self.next_dir = (0,0)

    def get_valid_directions(self, walls):
        """Mencari arah mana saja yang tidak terhalang dinding"""
        valid = []
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            test_rect = self.rect.copy()
            test_rect.x += dx * TILE_SIZE
            test_rect.y += dy * TILE_SIZE
            if not any(test_rect.colliderect(w) for w in walls):
                valid.append((dx, dy))
        return valid

    def move(self, dx, dy, walls):
        # Gerak dan sliding logic
        old_pos = self.rect.topleft
        
        self.rect.x += dx * self.vel
        for wall in walls:
            if self.rect.colliderect(wall):
                if dx > 0: self.rect.right = wall.left
                else: self.rect.left = wall.right

        self.rect.y += dy * self.vel
        for wall in walls:
            if self.rect.colliderect(wall):
                if dy > 0: self.rect.bottom = wall.top
                else: self.rect.top = wall.bottom
        
        return self.rect.topleft == old_pos # True jika berhenti/nabrak

class Game:
    def __init__(self):
        self.maze_data = generate_random_maze(COLS, ROWS)
        self.walls = []
        self.dots = []
        self.enemies = []
        self.player = None
        self.lives = 3
        self.score = 0
        self.game_over = False
        self.win = False
        self.load_map()

    def load_map(self):
        for r, row in enumerate(self.maze_data):
            for c, char in enumerate(row):
                x, y = c * TILE_SIZE, r * TILE_SIZE
                if char == "1":
                    # Dinding dibuat tipis dengan Rect lebih kecil di tengah
                    self.walls.append(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))
                elif char == "0":
                    self.dots.append(pygame.Rect(x + TILE_SIZE//2 - 2, y + TILE_SIZE//2 - 2, 4, 4))
                elif char == "P":
                    self.player = Entity(c, r, PLAYER_COLOR)
                elif char == "E":
                    self.enemies.append(Entity(c, r, ENEMY_COLOR, is_enemy=True))

    def update(self):
        if self.game_over or self.win: return

        # Kontrol Player
        keys = pygame.key.get_pressed()
        p_dx, p_dy = 0, 0
        if keys[pygame.K_LEFT]: p_dx = -1
        if keys[pygame.K_RIGHT]: p_dx = 1
        if keys[pygame.K_UP]: p_dy = -1
        if keys[pygame.K_DOWN]: p_dy = 1
        self.player.move(p_dx, p_dy, self.walls)

        # Logika AI Enemy (Random Navigation)
        for e in self.enemies:
            # Enemy mencoba berbelok hanya jika berada tepat di tengah tile grid
            if (e.rect.x - 6) % TILE_SIZE == 0 and (e.rect.y - 6) % TILE_SIZE == 0:
                valid_dirs = e.get_valid_directions(self.walls)
                
                # Jangan biarkan musuh berbalik arah kecuali buntu
                back_dir = (-e.dir[0], -e.dir[1])
                if len(valid_dirs) > 1 and back_dir in valid_dirs:
                    valid_dirs.remove(back_dir)
                
                e.dir = random.choice(valid_dirs)

            e.move(e.dir[0], e.dir[1], self.walls)

            # Collision dengan Player
            if e.rect.inflate(4, 4).colliderect(self.player.rect):
                self.lives -= 1
                if self.lives > 0:
                    # Reset posisi player ke awal
                    self.player.rect.topleft = (1 * TILE_SIZE + 6, 1 * TILE_SIZE + 6)
                else:
                    self.game_over = True

        # Makan Dot
        for dot in self.dots[:]:
            if self.player.rect.colliderect(dot):
                self.dots.remove(dot)
                self.score += 10
        
        if not self.dots:
            self.win = True

    def draw(self):
        screen.fill(BLACK)
        
        # Gambar Dinding (Efek Neon Tipis)
        for wall in self.walls:
            # Gambar garis luar saja agar tidak terlihat terlalu tebal
            pygame.draw.rect(screen, WALL_COLOR, wall, 1)
            inner_rect = wall.inflate(-24, -24)
            pygame.draw.rect(screen, WALL_COLOR, inner_rect)

        for dot in self.dots:
            pygame.draw.circle(screen, DOT_COLOR, dot.center, 3)
        
        # Gambar Player (Bulat)
        pygame.draw.circle(screen, self.player.color, self.player.rect.center, TILE_SIZE//3)
        
        # Gambar Enemy
        for e in self.enemies:
            pygame.draw.rect(screen, e.color, e.rect, border_radius=3)
            # Mata musuh
            pygame.draw.circle(screen, WHITE, (e.rect.x+5, e.rect.y+5), 2)
            pygame.draw.circle(screen, WHITE, (e.rect.right-5, e.rect.y+5), 2)

        # UI
        ui_bg = pygame.Rect(0, ROWS * TILE_SIZE, WIDTH, 60)
        pygame.draw.rect(screen, (20, 20, 30), ui_bg)
        pygame.draw.line(screen, WALL_COLOR, (0, ROWS * TILE_SIZE), (WIDTH, ROWS * TILE_SIZE), 2)
        
        info = font.render(f"LIVES: {self.lives} | SCORE: {self.score} | DOTS: {len(self.dots)}", True, WHITE)
        screen.blit(info, (15, ROWS * TILE_SIZE + 15))

        if self.game_over:
            self.draw_overlay("MISSION FAILED", ENEMY_COLOR)
        if self.win:
            self.draw_overlay("MAZE CLEARED!", PLAYER_COLOR)

    def draw_overlay(self, text, color):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0,0))
        msg = font.render(text, True, color)
        sub = font.render("Press 'R' to Restart with New Maze", True, WHITE)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 40))
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2))

def main():
    game = Game()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    if game.game_over or game.win:
                        game = Game()

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()