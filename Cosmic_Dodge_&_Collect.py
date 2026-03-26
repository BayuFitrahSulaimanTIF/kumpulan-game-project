import pygame
import random
import sys
import math

# Inisialisasi
pygame.init()

# Konstanta
WIDTH, HEIGHT = 500, 600
FPS = 60

# Warna
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
ORANGE = (255, 165, 0)
SPACE_BLUE = (10, 10, 35)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cosmic Guardian: Advanced Ship")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20, bold=True)
big_font = pygame.font.SysFont("Verdana", 36, bold=True)

class Player:
    def __init__(self):
        self.reset_pos()
        self.speed = 7
        self.lives = 3
        self.respawn_timer = 0 # Durasi berkedip (frames)
        self.thruster_frame = 0 # Untuk animasi api

    def reset_pos(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.respawn_timer = 120 # Kebal & kedip selama 2 detik (120 frames / 60 FPS)

    def draw(self, x_pos=None, y_pos=None, scale=1):
        # Gunakan posisi default jika tidak ditentukan (untuk UI nyawa)
        draw_x = x_pos if x_pos is not None else self.x
        draw_y = y_pos if y_pos is not None else self.y

        # Efek Berkedip saat Respawn
        if self.respawn_timer > 0:
            # Menggunakan fungsi sin untuk membuat kedipan halus
            if (self.respawn_timer // 5) % 2 == 0:
                return 

        # --- Animasi Roket (Hanya digambar jika ini adalah player utama) ---
        if x_pos is None:
            self.thruster_frame += 1
            thruster_size = random.randint(10, 20) # Api bergetar acak
            # Api Inti (Kuning)
            pygame.draw.polygon(screen, YELLOW, [
                (draw_x - 5, draw_y + 15), (draw_x + 5, draw_y + 15), (draw_x, draw_y + 15 + thruster_size)
            ])
            # Api Luar (Orange/Merah)
            pygame.draw.polygon(screen, ORANGE, [
                (draw_x - 3, draw_y + 15), (draw_x + 3, draw_y + 15), (draw_x, draw_y + 12 + thruster_size//2)
            ], 2)

        # --- Badan Pesawat ---
        # Sayap Belakang
        pygame.draw.rect(screen, CYAN, (draw_x - 20*scale, draw_y + 10*scale, 40*scale, 5*scale))
        # Segitiga Utama
        points = [(draw_x, draw_y - 25*scale), (draw_x - 15*scale, draw_y + 15*scale), (draw_x + 15*scale, draw_y + 15*scale)]
        pygame.draw.polygon(screen, CYAN, points)
        # Kaca Kokpit
        pygame.draw.circle(screen, WHITE, (int(draw_x), int(draw_y - 5*scale)), int(4*scale))

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.x > 25: self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - 25: self.x += self.speed
        
        # Kurangi timer respawn
        if self.respawn_timer > 0:
            self.respawn_timer -= 1

class FallingObject:
    def __init__(self, is_enemy=True, speed_boost=0):
        self.size = 30
        self.x = random.randint(self.size, WIDTH - self.size)
        self.y = -50
        self.is_enemy = is_enemy
        self.speed = random.randint(4, 6) + speed_boost

    def update(self):
        self.y += self.speed

    def draw(self):
        if self.is_enemy:
            pygame.draw.rect(screen, RED, (self.x - 15, self.y - 15, 30, 30), border_radius=5)
            pygame.draw.line(screen, WHITE, (self.x - 10, self.y - 10), (self.x + 10, self.y + 10), 2)
            pygame.draw.line(screen, WHITE, (self.x + 10, self.y - 10), (self.x - 10, self.y + 10), 2)
        else:
            points = [(self.x, self.y - 15), (self.x + 15, self.y), (self.x, self.y + 15), (self.x - 15, self.y)]
            pygame.draw.polygon(screen, YELLOW, points)
            pygame.draw.polygon(screen, WHITE, points, 2)

def main():
    player = Player()
    enemies = []
    crystals = []
    score = 0
    game_over = False
    spawn_timer = 0
    difficulty = 0

    while True:
        screen.fill(SPACE_BLUE)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_r:
                    main()

        if not game_over:
            player.move()
            spawn_timer += 1
            difficulty += 0.001

            if spawn_timer % 40 == 0:
                enemies.append(FallingObject(is_enemy=True, speed_boost=difficulty))
            if spawn_timer % 120 == 0:
                crystals.append(FallingObject(is_enemy=False, speed_boost=difficulty))

            # Update & Cek Tabrakan Musuh
            for e in enemies[:]:
                e.update()
                e.draw()
                
                # Cek tabrakan HANYA jika tidak sedang respawn (tidak berkedip)
                if player.respawn_timer == 0:
                    if math.hypot(e.x - player.x, e.y - player.y) < 30:
                        player.lives -= 1
                        enemies.clear()
                        crystals.clear()
                        player.reset_pos()
                        if player.lives <= 0:
                            game_over = True
                        break
                if e.y > HEIGHT: enemies.remove(e)

            # Update & Cek Kristal
            for c in crystals[:]:
                c.update()
                c.draw()
                if math.hypot(c.x - player.x, c.y - player.y) < 30:
                    score += 50
                    crystals.remove(c)
                elif c.y > HEIGHT: crystals.remove(c)

            score += 1
            player.draw()

            # --- UI CUSTOM LIVES (Gambar Pesawat Kecil) ---
            score_txt = font.render(f"SCORE: {score}", True, WHITE)
            screen.blit(score_txt, (20, 20))
            
            for i in range(player.lives):
                # Gambar pesawat mini di pojok kanan atas
                player.draw(x_pos=WIDTH - 40 - (i * 35), y_pos=35, scale=0.5)

        else:
            msg = big_font.render("MISSION FAILED!", True, RED)
            score_final = font.render(f"Final Score: {score}", True, WHITE)
            restart_msg = font.render("Press 'R' to Restart", True, YELLOW)
            screen.blit(msg, (WIDTH//2 - 160, HEIGHT//2 - 50))
            screen.blit(score_final, (WIDTH//2 - 80, HEIGHT//2 + 10))
            screen.blit(restart_msg, (WIDTH//2 - 110, HEIGHT//2 + 60))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()