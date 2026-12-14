import math
import os
import random
import sys
import pygame

# ------------------------------------------------------------
# Modern Christmas animation
# Keep christmas_bg.png in the same folder as this Python file.
# ------------------------------------------------------------
pygame.init()

WIDTH, HEIGHT = 1100, 620
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Merry Christmas | PHINNA")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH = os.path.join(BASE_DIR, "christmas_bg.png")

try:
    background_original = pygame.image.load(IMAGE_PATH).convert()
except pygame.error as error:
    pygame.quit()
    raise SystemExit(
        f"Could not load {IMAGE_PATH}. Keep christmas_bg.png beside christmas.py.\n{error}"
    )

# Fill the window while preserving the image's aspect ratio.
def cover_image(image, size):
    target_w, target_h = size
    source_w, source_h = image.get_size()
    scale = max(target_w / source_w, target_h / source_h)
    new_size = (int(source_w * scale), int(source_h * scale))
    scaled = pygame.transform.smoothscale(image, new_size)
    left = (new_size[0] - target_w) // 2
    top = (new_size[1] - target_h) // 2
    return scaled.subsurface((left, top, target_w, target_h)).copy()

background = cover_image(background_original, (WIDTH, HEIGHT))

# Snow particles: [x, y, radius, speed, horizontal drift, phase]
snow = []
for _ in range(190):
    snow.append([
        random.uniform(0, WIDTH),
        random.uniform(0, HEIGHT),
        random.uniform(0.8, 3.2),
        random.uniform(35, 115),
        random.uniform(-16, 16),
        random.uniform(0, math.tau),
    ])

# Small sparkles that briefly appear at random positions.
sparkles = []
for _ in range(24):
    sparkles.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(0, math.tau),
        random.uniform(1.5, 3.5),
    ])

# A soft translucent overlay makes the animation sit naturally on the artwork.
shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
shade.fill((2, 8, 25, 18))


def draw_snow(surface, dt, elapsed):
    for flake in snow:
        x, y, radius, speed, drift, phase = flake
        x += (drift + math.sin(elapsed * 1.3 + phase) * 10) * dt
        y += speed * dt

        if y > HEIGHT + 8:
            y = random.uniform(-35, -8)
            x = random.uniform(0, WIDTH)
        if x < -8:
            x = WIDTH + 5
        elif x > WIDTH + 8:
            x = -5

        flake[0], flake[1] = x, y
        alpha = random.randint(150, 235)
        color = (220, 238, 255, alpha)
        pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(radius)))


def draw_sparkles(surface, elapsed):
    for item in sparkles:
        x, y, phase, size = item
        pulse = (math.sin(elapsed * 2.7 + phase) + 1) / 2
        if pulse > 0.82:
            length = size * (1.0 + pulse)
            alpha = int(100 + pulse * 130)
            glow_layer = pygame.Surface((30, 30), pygame.SRCALPHA)
            cx = cy = 15
            color = (255, 238, 180, alpha)
            pygame.draw.line(glow_layer, color, (cx - length, cy), (cx + length, cy), 2)
            pygame.draw.line(glow_layer, color, (cx, cy - length), (cx, cy + length), 2)
            pygame.draw.circle(glow_layer, (255, 250, 220, alpha), (cx, cy), 2)
            surface.blit(glow_layer, (int(x) - 15, int(y) - 15))


def draw_sweep(surface, elapsed):
    # Occasional shooting star across the upper sky.
    cycle = elapsed % 9.0
    if cycle < 1.15:
        progress = cycle / 1.15
        x = int(-100 + progress * (WIDTH + 200))
        y = int(55 + progress * 105)
        trail = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(trail, (255, 238, 190, 155),
                         (x - 75, y - 24), (x, y), 3)
        pygame.draw.circle(trail, (255, 250, 225, 235), (x, y), 4)
        surface.blit(trail, (0, 0))


running = True
elapsed = 0.0

while running:
    dt = min(clock.tick(FPS) / 1000.0, 0.04)
    elapsed += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
            running = False

    screen.blit(background, (0, 0))
    screen.blit(shade, (0, 0))

    # Separate transparent layer lets snowflakes look soft and luminous.
    effects = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_snow(effects, dt, elapsed)
    draw_sparkles(effects, elapsed)
    screen.blit(effects, (0, 0))
    draw_sweep(screen, elapsed)

    pygame.display.flip()

pygame.quit()
sys.exit()
