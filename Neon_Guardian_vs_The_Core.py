import pygame
import sys
import math
import random

# Inisialisasi
pygame.init()

# Konstanta
WIDTH, HEIGHT = 600, 600
UI_HEIGHT = 50 
GAME_ZONE_HEIGHT = HEIGHT - UI_HEIGHT 
FPS = 60

# Warna
BLACK = (5, 5, 15)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
PURPLE = (180, 50, 255)
RED = (255, 50, 50)
GOLD = (255, 215, 0)
ORANGE = (255, 120, 0)
YELLOW = (255, 255, 0)
GREEN = (50, 255, 50)
BLUE = (0, 150, 255)
PINK = (255, 100, 200) # Warna untuk item nyawa

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Guardian: X-Fighter Evolution")
clock = pygame.time.Clock()
font_ui = pygame.font.SysFont("Consolas", 16, bold=True)
font_big = pygame.font.SysFont("Consolas", 50, bold=True)

class ExplosionParticle:
    def __init__(self, x, y, color=None):
        self.x, self.y = x, y
        self.vx = random.uniform(-6, 6)
        self.vy = random.uniform(-6, 6)
        self.lifetime = random.randint(30, 60)
        self.color = color if color else random.choice([RED, ORANGE, YELLOW, WHITE])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

    def draw(self):
        if self.lifetime > 0:
            size = self.lifetime // 6
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

class Bullet:
    def __init__(self, x, y, angle, speed, color, damage=10, radius=4, is_laser=False):
        self.x, self.y = x, y
        self.angle = angle
        self.speed = speed
        self.color = color
        self.damage = damage
        self.radius = radius
        self.is_laser = is_laser

    def update(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self):
        if self.is_laser:
            lx = self.x + math.cos(self.angle) * 40
            ly = self.y + math.sin(self.angle) * 40
            pygame.draw.line(screen, self.color, (self.x, self.y), (lx, ly), self.radius * 2)
            pygame.draw.line(screen, WHITE, (self.x, self.y), (lx, ly), self.radius // 2)
        else:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class DropItem:
    def __init__(self, x, y):
        self.x, self.y = x, y
        # 4. Tambahkan item nyawa cadangan (Life)
        self.type = random.choices(['power', 'shield', 'drone', 'life'], weights=[45, 20, 20, 15])[0]
        self.color = {'power': GOLD, 'shield': CYAN, 'drone': GREEN, 'life': PINK}[self.type]
        self.timer = 0

    def update(self):
        self.y += 2
        self.timer += 0.1
        self.x += math.sin(self.timer) * 1

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 12)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 12, 2)
        txt = font_ui.render(self.type[0].upper(), True, WHITE)
        screen.blit(txt, (self.x-5, self.y-8))

class Drone:
    def __init__(self, parent, side):
        self.parent = parent
        self.side = side 
        self.shoot_delay = random.randint(0, 30)
        self.x = self.parent.x + (40 * self.side)
        self.y = self.parent.y + 10

    def update(self, bullet_list):
        self.x = self.parent.x + (40 * self.side)
        self.y = self.parent.y + 10
        self.shoot_delay += 1
        if self.shoot_delay >= 20: 
            bullet_list.append(Bullet(self.x, self.y, -math.pi/2, 12, GREEN, 5, 3))
            self.shoot_delay = 0

    def draw(self):
        pts = [(self.x, self.y-10), (self.x-8, self.y+5), (self.x+8, self.y+5)]
        pygame.draw.polygon(screen, GREEN, pts)
        pygame.draw.polygon(screen, WHITE, pts, 1)

class Enemy:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.hp = 30
        self.timer = random.randint(0, 100)

    def update(self, player_x, player_y):
        self.timer += 1
        self.x += math.sin(self.timer * 0.04) * 3
        if self.x < 20: self.x = 20
        if self.x > WIDTH - 20: self.x = WIDTH - 20
        if self.timer % 150 == 0:
            angle = math.atan2(player_y - self.y, player_x - self.x)
            return Bullet(self.x, self.y, angle, 4, RED, 5)
        return None

    def draw(self):
        pts = [(self.x, self.y+15), (self.x-15, self.y-10), (self.x, self.y-5), (self.x+15, self.y-10)]
        pygame.draw.polygon(screen, PURPLE, pts)
        pygame.draw.polygon(screen, WHITE, pts, 1)

class Boss:
    def __init__(self, stage):
        self.x, self.y = WIDTH // 2, -100
        self.target_y = 150
        self.stage = stage
        self.max_hp = 1000 * stage
        self.hp = self.max_hp
        self.timer = 0
        self.pattern = 0
        self.pattern_timer = 0
        self.dying = False
        self.death_timer = 120 # 6. Animasi meledak lebih lama (2 detik)

    def update(self, player_x, player_y):
        if self.hp <= 0:
            self.dying = True
            self.death_timer -= 1
            return [] 

        if self.y < self.target_y: self.y += 2
        self.timer += 1
        self.pattern_timer += 1
        if self.pattern_timer > 200:
            self.pattern = random.randint(0, 5)
            self.pattern_timer = 0
            
        bullets = []
        if self.pattern == 0 and self.timer % 5 == 0:
            angle = self.timer * 0.2
            bullets.append(Bullet(self.x, self.y, angle, 5, ORANGE))
        elif self.pattern == 1 and self.timer % 40 == 0:
            for i in range(15 + self.stage):
                bullets.append(Bullet(self.x, self.y, (i/(15+self.stage))*math.pi*2, 4, PURPLE))
        elif self.pattern == 2 and self.timer % 10 == 0:
            angle = math.atan2(player_y - self.y, player_x - self.x)
            bullets.append(Bullet(self.x, self.y, angle, 7, RED))
        return bullets

    def draw(self):
        if self.dying: return 
        s = min(self.stage * 12, 100)
        
        # 5. Model pesawat boss berbeda tiap stage
        if self.stage % 3 == 1:
            body = [(self.x-40-s, self.y-20), (self.x+40+s, self.y-20), (self.x+60+s, self.y+20), (self.x, self.y+60+s), (self.x-60-s, self.y+20)]
            color = RED
        elif self.stage % 3 == 2:
            body = [(self.x, self.y-30), (self.x+70+s, self.y+10), (self.x+40+s, self.y+60+s), (self.x-40-s, self.y+60+s), (self.x-70-s, self.y+10)]
            color = PURPLE
        else:
            body = [(self.x-80-s, self.y), (self.x, self.y-40-s), (self.x+80+s, self.y), (self.x+20, self.y+80), (self.x-20, self.y+80)]
            color = ORANGE

        pygame.draw.polygon(screen, color, body)
        pygame.draw.polygon(screen, WHITE, body, 3)
        pygame.draw.rect(screen, (50,0,0), (WIDTH//2-200, 40, 400, 15))
        pygame.draw.rect(screen, RED, (WIDTH//2-200, 40, int(400 * (self.hp/self.max_hp)), 15))

class Player:
    def __init__(self):
        self.lives = 3
        self.hp = 100
        self.power_level = 1
        self.drones = []
        self.bullets = []
        self.x, self.y = WIDTH//2, GAME_ZONE_HEIGHT - 100
        self.shield_timer = 180
        self.shoot_delay = 0
        self.blink_timer = 0

    def draw_ship(self, x, y, scale=1.0):
        if self.shield_timer > 0:
            self.blink_timer += 1
            if (self.blink_timer // 5) % 2 == 0: return 

        fire_h = random.randint(15, 25) * scale
        pygame.draw.polygon(screen, ORANGE, [(x-5*scale, y+10*scale), (x+5*scale, y+10*scale), (x, y+(10+fire_h)*scale)])
        pygame.draw.rect(screen, BLUE, (x-25*scale, y+5*scale, 50*scale, 5*scale))
        pygame.draw.polygon(screen, BLUE, [(x-35*scale, y+5*scale), (x, y-15*scale), (x+35*scale, y+5*scale)])
        pygame.draw.polygon(screen, CYAN, [(x-12*scale, y+15*scale), (x, y-35*scale), (x+12*scale, y+15*scale)])
        pygame.draw.circle(screen, WHITE, (int(x), int(y-10*scale)), int(4*scale))
        pygame.draw.polygon(screen, WHITE, [(x-12*scale, y+15*scale), (x, y-35*scale), (x+12*scale, y+15*scale)], 2)

    def shoot(self):
        dmg = 10 + self.power_level
        # 2. Power Level dibatasi sampai 10
        p_lvl = min(self.power_level, 10)
        
        if p_lvl <= 5:
            for i in range(p_lvl):
                off = (i - (p_lvl-1)/2) * 10
                self.bullets.append(Bullet(self.x + off, self.y-20, -math.pi/2, 15, WHITE, dmg))
        else:
            num_lasers = 1 + (p_lvl - 6) // 2
            for i in range(num_lasers):
                off = (i - (num_lasers-1)/2) * 25
                width = min(20, 5 + (p_lvl-5))
                self.bullets.append(Bullet(self.x + off, self.y-30, -math.pi/2, 20, BLUE, dmg, width, True))

    def move(self):
        keys = pygame.key.get_pressed()
        speed = 8
        if keys[pygame.K_LEFT] and self.x > 30: self.x -= speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - 30: self.x += speed
        if keys[pygame.K_UP] and self.y > 100: self.y -= speed
        if keys[pygame.K_DOWN] and self.y < GAME_ZONE_HEIGHT - 30: self.y += speed
        
        if keys[pygame.K_SPACE] and self.shoot_delay <= 0:
            self.shoot()
            self.shoot_delay = 7
        
        if self.shoot_delay > 0: self.shoot_delay -= 1
        if self.shield_timer > 0: self.shield_timer -= 1
        for d in self.drones: d.update(self.bullets)

def main():
    player = Player()
    wave = 1
    enemies = []
    items = []
    bullets_enemy = []
    particles = []
    boss = None
    game_over = False
    
    # 3. Jumlah musuh awal ditambahkan
    enemies = [Enemy(random.randint(50, WIDTH-50), random.randint(50, 200)) for _ in range(8)]

    while True:
        screen.fill(BLACK)
        # 1. Stage dibatasi sampai 10, masing-masing 10 waves
        stage = min(((wave - 1) // 10) + 1, 10)
        sub_wave = ((wave - 1) % 10) + 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_r: main()

        if not game_over:
            player.move()

            # Logic Item
            for it in items[:]:
                it.update()
                if math.hypot(it.x-player.x, it.y-player.y) < 30:
                    if it.type == 'power': 
                        if player.power_level < 10: player.power_level += 1
                    elif it.type == 'shield': player.shield_timer = 400
                    elif it.type == 'life': player.lives += 1 # 4. Tambah nyawa
                    elif it.type == 'drone' and len(player.drones) < 2:
                        player.drones.append(Drone(player, 1 if len(player.drones)==0 else -1))
                    items.remove(it)
                elif it.y > GAME_ZONE_HEIGHT: items.remove(it)

            # Logic Peluru Player
            for pb in player.bullets[:]:
                pb.update()
                hit = False
                for en in enemies[:]:
                    if math.hypot(pb.x-en.x, pb.y-en.y) < 25:
                        en.hp -= pb.damage
                        if not pb.is_laser: hit = True
                        if en.hp <= 0:
                            if random.random() < 0.35:
                                items.append(DropItem(en.x, en.y))
                            enemies.remove(en)
                        break
                
                if boss and not boss.dying and math.hypot(pb.x-boss.x, pb.y-boss.y) < 80:
                    boss.hp -= pb.damage
                    if not pb.is_laser: hit = True

                if pb.y < 0 or (hit and not pb.is_laser): 
                    if pb in player.bullets: player.bullets.remove(pb)

            # 1. Wave 10 adalah Boss
            if sub_wave == 10 and not boss: 
                boss = Boss(stage)
                enemies.clear()
                bullets_enemy.clear()
            
            if boss:
                new_bullets = boss.update(player.x, player.y)
                if new_bullets: bullets_enemy.extend(new_bullets)
                
                if boss.dying:
                    # 6. Efek ledakan boss diperbaiki (lebih masif)
                    for _ in range(8):
                        particles.append(ExplosionParticle(boss.x + random.randint(-60, 60), boss.y + random.randint(-60, 60)))
                    if boss.death_timer <= 0:
                        boss = None
                        wave += 1
                        bullets_enemy.clear()
                        player.shield_timer = 180
                        if wave > 100: game_over = True # Tamat di stage 10 wave 10
            elif not enemies:
                wave += 1
                bullets_enemy.clear() 
                if sub_wave < 9:
                    # 3. Jumlah musuh ditambahkan berdasarkan stage
                    enemies = [Enemy(random.randint(50, WIDTH-50), random.randint(30, 150)) for _ in range(6 + stage + sub_wave)]

            for en in enemies:
                nb = en.update(player.x, player.y)
                if nb: bullets_enemy.append(nb)

            # Logic Peluru Musuh
            for eb in bullets_enemy[:]:
                eb.update()
                if eb.y > GAME_ZONE_HEIGHT: 
                    bullets_enemy.remove(eb)
                elif player.shield_timer <= 0 and math.hypot(eb.x-player.x, eb.y-player.y) < 20:
                    player.hp -= eb.damage
                    if eb in bullets_enemy: bullets_enemy.remove(eb)
                    if player.hp <= 0:
                        if player.lives > 0:
                            player.lives -= 1
                            player.hp = 100
                            player.power_level = max(1, player.power_level - 1)
                            player.shield_timer = 240 
                            bullets_enemy.clear()
                        else: game_over = True

            for p in particles[:]:
                p.update()
                if p.lifetime <= 0: particles.remove(p)

        # Rendering
        for it in items: it.draw()
        for d in player.drones: d.draw()
        for eb in bullets_enemy: eb.draw()
        for pb in player.bullets: pb.draw()
        for en in enemies: en.draw()
        if boss: boss.draw()
        for p in particles: p.draw()
        
        if not game_over: player.draw_ship(player.x, player.y)
        if player.shield_timer > 0:
            pygame.draw.circle(screen, CYAN, (int(player.x), int(player.y)), 50, 2)

        # UI
        pygame.draw.rect(screen, (30,30,30), (0, GAME_ZONE_HEIGHT, WIDTH, UI_HEIGHT))
        pygame.draw.rect(screen, (100,0,0), (20, HEIGHT-35, 150, 20))
        pygame.draw.rect(screen, GREEN, (20, HEIGHT-35, int(150 * (player.hp/100)), 20))
        for i in range(player.lives):
            player.draw_ship(200 + (i*35), HEIGHT-25, 0.4)
        
        txt = font_ui.render(f"STAGE: {stage}/10  WAVE: {sub_wave}  POWER: {player.power_level}/10", True, WHITE)
        screen.blit(txt, (WIDTH-350, HEIGHT-35))

        if game_over:
            msg_text = "MISSION ACCOMPLISHED" if wave > 100 else "MISSION FAILED"
            msg = font_big.render(msg_text, True, GOLD if wave > 100 else RED)
            screen.blit(msg, (WIDTH//2-250, HEIGHT//2))
            retry = font_ui.render("Press 'R' to Restart", True, WHITE)
            screen.blit(retry, (WIDTH//2-80, HEIGHT//2+60))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()