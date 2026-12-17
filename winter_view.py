import math
from pathlib import Path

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


def build_arena():
    asset = Path(__file__).with_name("assets") / "winter-lights.png"
    photo = pygame.image.load(str(asset)).convert()
    arena = pygame.transform.smoothscale(photo, (WIDTH, HEIGHT))
    glass = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    court = pygame.Rect(24, TOP, WIDTH - 48, BOTTOM - TOP)
    pygame.draw.rect(glass, (6, 22, 42, 105), court, border_radius=18)
    for width, alpha in ((14, 14), (9, 22), (5, 48)):
        pygame.draw.rect(glass, (63, 180, 246, alpha), court.inflate(width, width), width, border_radius=20)
        arena.blit(glass, (0, 0))
        glass.fill((0, 0, 0, 0))
    pygame.draw.rect(arena, "#85DFFF", court, 2, border_radius=18)
    bottom_bar = pygame.Rect(126, 508, WIDTH - 252, 33)
    pygame.draw.rect(glass, (5, 20, 42, 219), bottom_bar, border_radius=13)
    pygame.draw.rect(glass, (110, 192, 230, 150), bottom_bar, 1, border_radius=13)
    arena.blit(glass, (0, 0))
    center = (WIDTH // 2, (TOP + BOTTOM) // 2)
    pygame.draw.circle(arena, "#173C60", center, 72, 1)
    for y in range(TOP + 14, BOTTOM - 10, 18):
        pygame.draw.line(arena, "#295D82", (center[0], y), (center[0], y + 8), 2)
    for x in (235, 665):
        panel = pygame.Rect(x - 61, 10, 122, 72)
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
        previous = center
        for age, (x, y) in enumerate(reversed(ball["trail"])):
            radius = (17 if hot else 12) - age
            spark = glow(radius, aura)
            point = (round(x), round(y))
            screen.blit(spark, spark.get_rect(center=point))
            if hot:
                pygame.draw.line(screen, "#FB772F", previous, point, max(1, 6 - age))
                if age < 4:
                    pygame.draw.aaline(screen, "#FFCC80", previous, point)
                if age % 2 == 0:
                    offset = (age + 3) * (-1 if age % 4 else 1)
                    pygame.draw.circle(screen, "#F2994F", (point[0], point[1] + offset), 1)
            previous = point
    halo = glow(size + (15 if hot else 10), aura)
    screen.blit(halo, halo.get_rect(center=center))
    pygame.draw.circle(screen, "#FF894B" if hot else "#77DCFF", center, size + 2)
    pygame.draw.circle(screen, "#C73519" if hot else "#9FDFFF", center, size)
    if hot:
        x, y = center
        r = size
        pygame.draw.circle(screen, "#FFBA56", center, r, 2)
        ridge = [(x - r // 2, y - r // 2), (x, y - 2), (x - 2, y + 2), (x + r // 2, y + r // 2)]
        pygame.draw.aalines(screen, "#FFDA92", False, ridge)
    pygame.draw.circle(screen, "#FFF4CD" if hot else WHITE, (center[0] - 3, center[1] - 3), 2)
def draw(screen, arena, fonts, player, bot, ball, score, state):
    small, large = fonts
    screen.blit(arena, (0, 0))
    draw_snow(screen, pygame.time.get_ticks())
    draw_paddle(screen, player, MINT, "#287D83")
    draw_paddle(screen, bot, GOLD, "#A45348")
    draw_ball(screen, ball, state == "play")
    label(screen, small, "ИГРОК", MINT, 235, 28)
    label(screen, large, str(score["player"]), WHITE, 235, 57)
    label(screen, small, "КОМПЬЮТЕР", GOLD, 665, 28)
    label(screen, large, str(score["bot"]), WHITE, 665, 57)
    label(screen, small, "ЗИМНИЙ ПАДЛ", WHITE, WIDTH // 2, 25)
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
