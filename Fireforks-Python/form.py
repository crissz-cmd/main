import pygame
import math
import random
import sys

pygame.init()
W, H = 900, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Elegant Fireworks")
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)

# Surface untuk efek trail & alpha blending
effect_surf = pygame.Surface((W, H), pygame.SRCALPHA)

# ── Palette Warna Harmonis ──
PALETTES = [
    {"core": (255, 215, 0),  "accent": (255, 107, 138)},  # Gold + Rose
    {"core": (0, 229, 255),  "accent": (170, 128, 255)},  # Cyan + Lavender
    {"core": (255, 138, 101),"accent": (255, 213, 79)},   # Peach + Sunflower
    {"core": (179, 136, 255),"accent": (255, 128, 171)},  # Soft Purple + Pink
    {"core": (105, 240, 174),"accent": (24, 255, 255)},   # Mint + Aqua
    {"core": (255, 171, 64), "accent": (224, 64, 251)},   # Tangerine + Violet
]

# ── Bintang Background ──
STARS = [{"x": random.uniform(0, W), "y": random.uniform(0, H),
          "r": random.uniform(0.5, 1.5), "phase": random.uniform(0, 2 * math.pi)} for _ in range(120)]

# ── Class: Particle ──
class Particle:
    def __init__(self, x, y, color, vel, life, size, gravity=0.04, friction=0.985):
        self.x, self.y = x, y
        self.color = color
        self.vx, self.vy = vel
        self.life = self.max_life = life
        self.size = size
        self.gravity = gravity
        self.friction = friction
        self.alpha = 255
        self.sparkle = random.random()

    def update(self):
        self.vx *= self.friction
        self.vy *= self.friction
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        progress = 1 - self.life / self.max_life
        self.alpha = max(0, int(255 * (1 - progress * progress)))
        self.sparkle = random.random()

    def draw(self, surf):
        if self.alpha <= 0: return
        r, g, b = self.color
        # Glow
        glow_r = max(0, int(self.size * 2.5 + self.sparkle * 2))
        pygame.draw.circle(surf, (r, g, b, max(0, int(self.alpha * 0.35))), (int(self.x), int(self.y)), glow_r)
        # Core
        core_r = max(0, int(self.size * (0.5 + 0.5 * self.alpha / 255)))
        pygame.draw.circle(surf, (r, g, b, self.alpha), (int(self.x), int(self.y)), core_r)
        # Spark
        if self.alpha > 150:
            pygame.draw.circle(surf, (255, 255, 255, self.alpha - 150), (int(self.x), int(self.y)), max(0, int(self.size * 0.3)))

# ── Class: Rocket ──
class Rocket:
    def __init__(self, sx, sy, tx, ty, palette):
        self.x, self.y = sx, sy
        self.tx, self.ty = tx, ty
        self.palette = palette
        dx, dy = tx - sx, ty - sy
        dist = math.hypot(dx, dy)
        speed = 4.0
        self.vx = (dx / dist) * speed
        self.vy = (dy / dist) * speed
        self.dist_total = dist
        self.dist_traveled = 0
        self.trail = []
        self.alive = True

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 12: self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        self.dist_traveled += math.hypot(self.vx, self.vy)
        if self.dist_traveled >= self.dist_total:
            self.alive = False

    def draw(self, surf):
        r, g, b = self.palette["core"]
        for i, (tx, ty) in enumerate(self.trail):
            a = int(150 * (i / len(self.trail)))
            pygame.draw.circle(surf, (r, g, b, a), (int(tx), int(ty)), 1.5)
        pygame.draw.circle(surf, (255, 255, 255, 200), (int(self.x), int(self.y)), 2)
        pygame.draw.circle(surf, (r, g, b, 100), (int(self.x), int(self.y)), 5)

# ── Class: Explosion ──
class Explosion:
    def __init__(self, x, y, palette):
        self.x, self.y = x, y
        self.palette = palette
        self.particles = []
        self.flash = 255
        self.alive = True
        count = random.randint(60, 90)
        typ = random.randint(0, 3)
        if typ == 0: self._sphere(count)
        elif typ == 1: self._double_ring(count)
        elif typ == 2: self._willow(count)
        else: self._chrysanthemum(count)

    def _add(self, angle, speed, color, life, size, gravity=None):
        grav = gravity if gravity else 0.04
        self.particles.append(Particle(self.x, self.y, color,
                                       (math.cos(angle) * speed, math.sin(angle) * speed),
                                       life, size, grav))

    def _sphere(self, n):
        for _ in range(n):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(1, 5)
            col = random.choice([self.palette["core"], self.palette["accent"]])
            self._add(ang, spd, col, random.randint(50, 80), random.uniform(1, 2.5))

    def _double_ring(self, n):
        for i in range(n):
            ang = (i / n) * 2 * math.pi
            self._add(ang, 2.5, self.palette["core"], random.randint(55, 75), random.uniform(1.5, 2))
            self._add(ang, 4.5, self.palette["accent"], random.randint(45, 65), random.uniform(1, 2))

    def _willow(self, n):
        for _ in range(n):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(1.5, 4)
            col = random.choice([self.palette["core"], self.palette["accent"]])
            self._add(ang, spd, col, random.randint(70, 100), random.uniform(1, 2), gravity=0.07)

    def _chrysanthemum(self, n):
        for _ in range(n):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(2, 5.5)
            col = random.choice([self.palette["core"], self.palette["accent"]])
            self._add(ang, spd, col, random.randint(60, 90), random.uniform(1, 2.2))

    def update(self):
        self.flash = max(0, self.flash - 8)
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        if not self.particles and self.flash <= 0:
            self.alive = False

    def draw(self, surf):
        if self.flash > 0:
            r, g, b = self.palette["core"]
            pygame.draw.circle(surf, (255, 255, 255, self.flash), (int(self.x), int(self.y)), 25)
            pygame.draw.circle(surf, (r, g, b, int(self.flash * 0.4)), (int(self.x), int(self.y)), 35)
        for p in self.particles:
            p.draw(surf)

# ── State ──
rockets = []
explosions = []
frame_count = 0

def launch(tx, ty):
    sx = random.uniform(W * 0.2, W * 0.8)
    sy = H
    palette = random.choice(PALETTES)
    rockets.append(Rocket(sx, sy, tx, ty, palette))

# ── Main Loop ──
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            launch(event.pos[0], event.pos[1])
            if random.random() > 0.5:
                pygame.time.set_timer(pygame.USEREVENT, random.randint(150, 400))
        elif event.type == pygame.USEREVENT:
            launch(random.uniform(W * 0.2, W * 0.8), random.uniform(H * 0.15, H * 0.35))

    # Auto launch
    if frame_count % 90 == 0:
        launch(random.uniform(W * 0.15, W * 0.85), random.uniform(H * 0.1, H * 0.4))
        if random.random() > 0.6:
            pygame.time.set_timer(pygame.USEREVENT, random.randint(200, 600))

    # Fade trail
    effect_surf.fill((10, 10, 15, 25))

    # Stars
    for s in STARS:
        s["phase"] += 0.015
        a = int(40 + 30 * math.sin(s["phase"]))
        pygame.draw.circle(effect_surf, (255, 255, 255, a), (int(s["x"]), int(s["y"])), s["r"])

    # Rockets
    for r in rockets:
        r.update()
        r.draw(effect_surf)

    # Explosion trigger
    for i, r in enumerate(rockets):
        if not r.alive:
            explosions.append(Explosion(r.x, r.y, r.palette))
            rockets.pop(i)
            break  # safe pop

    # Explosions
    for e in explosions:
        e.update()
        e.draw(effect_surf)
    explosions = [e for e in explosions if e.alive]

    # Blit & Draw cursor hint
    screen.fill((10, 10, 15))
    screen.blit(effect_surf, (0, 0))

    mx, my = pygame.mouse.get_pos()
    pygame.draw.circle(screen, (255, 255, 255, 80), (mx, my), 8)
    pygame.draw.circle(screen, (0, 0, 0, 80), (mx, my), 8)
    pygame.draw.line(screen, (255, 255, 255, 120), (mx - 15, my), (mx - 5, my), 1)
    pygame.draw.line(screen, (255, 255, 255, 120), (mx + 5, my), (mx + 15, my), 1)
    pygame.draw.line(screen, (255, 255, 255, 120), (mx, my - 15), (mx, my - 5), 1)
    pygame.draw.line(screen, (255, 255, 255, 120), (mx, my + 5), (mx, my + 15), 1)

    pygame.display.flip()
    clock.tick(60)
    frame_count += 1

pygame.quit()
sys.exit()