import math
import random
from functools import lru_cache

import pygame

WIDTH, HEIGHT = 900, 560
TOP, BOTTOM = 92, 486
MINT, GOLD = "#7FF4E1", "#FFB28F"
WHITE, ICE = "#F2FAFF", "#A9C6DE"
RADIUS, LARGE_RADIUS = 9, 15
BUMPER, BUMPER_H = 4, 15


def ball_radius(ball):
    if ball["hits"] % 4 == 2:
        return LARGE_RADIUS
    return RADIUS


def paint_sky(arena):
    for y in range(HEIGHT):
        pygame.draw.line(arena, (6 + y // 60, 16 + y // 38, 35 + y // 24), (0, y), (WIDTH, y))
    light = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for band, color in enumerate(((26, 132, 140), (34, 196, 163), (105, 117, 230))):
        path = [(x, 43 + band * 19 + 21 * math.sin(x / 155 + band))
                for x in range(-20, WIDTH + 40, 20)]
        for width, alpha in ((66, 12), (43, 19), (22, 30), (8, 39)):
            pygame.draw.lines(light, (*color, alpha), False, path, width)
        arena.blit(light, (0, 0))
        light.fill((0, 0, 0, 0))
    ridge = [(0, 83), (47, 64), (85, 77), (145, 52), (194, 75), (231, 66),
             (296, 85), (365, 64), (415, 81), (497, 66), (565, 84), (650, 61),
             (705, 70), (785, 52), (838, 76), (881, 66), (900, 81)]
    pygame.draw.polygon(arena, "#101D36", [*ridge, (WIDTH, 117), (0, 117)])
    pygame.draw.lines(arena, "#416781", False, ridge)


def build_arena():
    arena = pygame.Surface((WIDTH, HEIGHT)).convert()
    paint_sky(arena)
    court = pygame.Rect(24, TOP, WIDTH - 48, BOTTOM - TOP)
    pygame.draw.rect(arena, "#0E263D", court.inflate(12, 12), border_radius=24)
    pygame.draw.rect(arena, "#18364F", court, border_radius=18)
    for y in range(TOP + 12, BOTTOM - 11):
        depth = (y - TOP) // 28
        pygame.draw.line(arena, (22 - depth // 2, 52 - depth, 77 - depth), (34, y), (WIDTH - 35, y))
    for inset in range(10, 58, 8):
        border = court.inflate(-inset * 2, -inset * 2)
        color = (25 + inset // 7, 54 + inset // 5, 76 + inset // 4)
        pygame.draw.rect(arena, color, border, 1, border_radius=18)
    for x in range(64, WIDTH - 40, 54):
        pygame.draw.line(arena, "#20425F", (x, TOP + 10), (x, BOTTOM - 10))
    for y in range(TOP + 36, BOTTOM, 36):
        pygame.draw.line(arena, "#20425F", (34, y), (WIDTH - 34, y))
    center = (WIDTH // 2, (TOP + BOTTOM) // 2)
    pygame.draw.circle(arena, "#355C79", center, 78, 2)
    pygame.draw.circle(arena, "#284C69", center, 59, 1)
    pygame.draw.line(arena, "#355C79", (center[0], TOP + 8), (center[0], BOTTOM - 8), 2)
    snow = random.Random(26)
    for _ in range(112):
        x, y = snow.randrange(32, WIDTH - 32), snow.randrange(TOP + 7, BOTTOM - 7)
        pygame.draw.circle(arena, "#456783", (x, y), snow.choice((1, 1, 2)))
    pygame.draw.rect(arena, "#5C9CB9", (24, TOP, WIDTH - 48, BOTTOM - TOP), 2, border_radius=18)
    for x in range(49, WIDTH - 40, 25):
        color = MINT if x % 2 else GOLD
        pygame.draw.circle(arena, color, (x, TOP), 2)
        pygame.draw.circle(arena, color, (x, BOTTOM), 2)
    for x in (100, 800):
        panel = pygame.Rect(x - 70, 10, 140, 72)
        pygame.draw.rect(arena, "#0B1C32", panel, border_radius=15)
        edge = MINT if x < WIDTH // 2 else GOLD
        pygame.draw.line(arena, edge, (x - 24, 81), (x + 24, 81), 2)
    return arena


def draw_snow(screen, elapsed):
    for i in range(28):
        x = (137 * i + elapsed // (44 + i % 9)) % WIDTH
        y = 492 + (i * 17 + elapsed // (68 + i % 13)) % 16
        shade = "#5E879D" if i % 4 == 0 else "#30516D"
        pygame.draw.circle(screen, shade, (x, y), 2 if i % 7 == 0 else 1)
@lru_cache(maxsize=64)
def text_surface(font, message, color):
    return font.render(message, True, color)


def label(screen, font, message, color, x, y):
    image = text_surface(font, message, color)
    screen.blit(image, image.get_rect(center=(x, y)))


def snowflake(screen, x, y, radius, color):
    for angle in (0, math.pi / 3, 2 * math.pi / 3):
        dx, dy = math.cos(angle) * radius, math.sin(angle) * radius
        pygame.draw.line(screen, color, (x - dx, y - dy), (x + dx, y + dy), 2)


def draw_paddle(screen, pad, color, fill):
    pygame.draw.rect(screen, fill, pad.inflate(5, 6), border_radius=8)
    pygame.draw.rect(screen, color, pad, border_radius=7)
    for y in (pad.top, pad.bottom - BUMPER_H):
        cap = pygame.Rect(pad.left - BUMPER, y, pad.width + 2 * BUMPER, BUMPER_H)
        pygame.draw.rect(screen, fill, cap, border_radius=6)
        pygame.draw.rect(screen, color, cap, 2, border_radius=6)
    pygame.draw.circle(screen, fill, pad.center, 8)
    pygame.draw.circle(screen, WHITE, (pad.centerx, pad.centery + 3), 4)
    pygame.draw.circle(screen, WHITE, (pad.centerx, pad.centery - 3), 3)
    pygame.draw.line(screen, GOLD, (pad.centerx - 3, pad.centery), (pad.centerx + 3, pad.centery))
@lru_cache(maxsize=32)
def glow(radius, color):
    stamp = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
    center = (radius + 1, radius + 1)
    for size in range(radius, 0, -1):
        alpha = (radius - size + 1) * 125 // radius
        pygame.draw.circle(stamp, (*color, alpha), center, size)
    return stamp


def draw_ball(screen, ball, active):
    center = (round(ball["x"]), round(ball["y"]))
    size = ball_radius(ball)
    hot = ball["hits"] >= 4
    aura = (255, 104, 49) if hot else (72, 196, 255)
    if active:
        for age, (x, y) in enumerate(reversed(ball["trail"])):
            radius = (17 if hot else 12) - age
            spark = glow(radius, aura)
            screen.blit(spark, spark.get_rect(center=(round(x), round(y))))
    halo = glow(size + (15 if hot else 10), aura)
    screen.blit(halo, halo.get_rect(center=center))
    pygame.draw.circle(screen, "#FF894B" if hot else "#77DCFF", center, size + 2)
    pygame.draw.circle(screen, "#FFF1BC" if hot else WHITE, center, size)
    pygame.draw.circle(screen, "#FFFFFF", (center[0] - 2, center[1] - 2), 3)
def draw(screen, arena, fonts, player, bot, ball, score, state):
    small, large = fonts
    screen.blit(arena, (0, 0))
    draw_snow(screen, pygame.time.get_ticks())
    draw_paddle(screen, player, MINT, "#287D83")
    draw_paddle(screen, bot, GOLD, "#A45348")
    draw_ball(screen, ball, state == "play")
    label(screen, small, "ИГРОК", MINT, 100, 28)
    label(screen, large, str(score["player"]), WHITE, 100, 57)
    label(screen, small, "КОМПЬЮТЕР", GOLD, 800, 28)
    label(screen, large, str(score["bot"]), WHITE, 800, 57)
    label(screen, small, "ЗИМНИЙ ПАДЛ", WHITE, WIDTH // 2, 24)
    for i in range(4):
        color = GOLD if ball["hits"] > i else "#34516E"
        pygame.draw.rect(screen, color, (394 + i * 29, 42, 24, 5), border_radius=2)
    heat = "ОГНЕННЫЙ МЯЧ" if ball["hits"] >= 4 else f'Удары {ball["hits"]}/4'
    if ball_radius(ball) == LARGE_RADIUS:
        heat += "   /   БОЛЬШОЙ МЯЧ"
    label(screen, small, heat, GOLD if ball["hits"] >= 4 else ICE, WIDTH // 2, 67)
    if state != "play":
        titles = {"serve": "На лёд!", "pause": "Пауза",
                  "end": "Победа!" if score["player"] > score["bot"] else "Компьютер выиграл"}
        hints = {"serve": "Пробел — подать мяч", "pause": "Пробел — продолжить", "end": "R — новый матч"}
        pygame.draw.rect(screen, "#0B1D33", (239, 211, 422, 156), border_radius=24)
        pygame.draw.rect(screen, "#4E8CAF", (239, 211, 422, 156), 2, border_radius=24)
        snowflake(screen, 273, 244, 10, MINT)
        snowflake(screen, 627, 244, 10, MINT)
        label(screen, large, titles[state], WHITE, WIDTH // 2, 271)
        label(screen, small, hints[state], MINT, WIDTH // 2, 323)
    label(screen, small, "↑ / ↓   движение     ПРОБЕЛ   подача / пауза     R   заново     ESC   выход",
          ICE, WIDTH // 2, 523)
