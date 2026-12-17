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
    asset = Path(__file__).with_name("assets") / "new-year-village.png"
    photo = pygame.image.load(str(asset)).convert()
    arena = pygame.transform.smoothscale(photo, (WIDTH, HEIGHT))
    layer = pygame.Surface((WIDTH * 3, HEIGHT * 3), pygame.SRCALPHA)
    court = pygame.Rect(28 * 3, TOP * 3, (WIDTH - 56) * 3, (BOTTOM - TOP) * 3)
    pygame.draw.rect(layer, (5, 16, 35, 44), court, border_radius=78)
    for width, alpha in ((33, 22), (21, 40), (12, 88), (6, 235)):
        pygame.draw.rect(layer, (255, 158, 85, alpha), court.inflate(width, width), width, border_radius=81)
    pygame.draw.rect(layer, "#FFE7BF", court, 4, border_radius=78)
    for y in range(TOP + 24, BOTTOM - 10, 23):
        pygame.draw.line(layer, (255, 208, 161, 130), (WIDTH * 3 // 2, y * 3), (WIDTH * 3 // 2, (y + 10) * 3), 4)
    badge = [(348, 28), (552, 28), (574, 60), (552, TOP), (348, TOP), (326, 60)]
    points = [(x * 3, y * 3) for x, y in badge]
    pygame.draw.polygon(layer, "#091B31", points)
    for width, color in ((21, (255, 153, 77, 65)), (11, (255, 166, 94, 175)), (5, "#FFDEAE")):
        pygame.draw.lines(layer, color, True, points, width)
    arena.blit(pygame.transform.smoothscale(layer, (WIDTH, HEIGHT)), (0, 0))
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


@lru_cache(maxsize=4)
def paddle_sprite(width, height, color, fill):
    sprite = pygame.Surface(((width + 20) * 3, (height + 12) * 3), pygame.SRCALPHA)
    body = pygame.Rect(30, 18, width * 3, height * 3)
    for spread, alpha in ((26, 22), (17, 40), (9, 60)):
        pygame.draw.rect(sprite, (*pygame.Color(color)[:3], alpha), body.inflate(spread, spread), border_radius=22)
    pygame.draw.rect(sprite, fill, body, border_radius=21)
    pygame.draw.rect(sprite, color, body, 4, border_radius=21)
    for y in (body.top, body.bottom - BUMPER_H * 3):
        cap = pygame.Rect(body.left - BUMPER * 3, y, body.width + 2 * BUMPER * 3, BUMPER_H * 3)
        pygame.draw.rect(sprite, fill, cap, border_radius=23)
        pygame.draw.rect(sprite, color, cap, 4, border_radius=23)
    return pygame.transform.smoothscale(sprite, (width + 20, height + 12))


def draw_paddle(screen, pad, color, fill):
    sprite = paddle_sprite(pad.width, pad.height, color, fill)
    screen.blit(sprite, sprite.get_rect(center=pad.center))
@lru_cache(maxsize=32)
def glow(radius, color):
    stamp = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
    center = (radius + 1, radius + 1)
    for size in range(radius, 0, -1):
        alpha = (radius - size + 1) * 125 // radius
        pygame.draw.circle(stamp, (*color, alpha), center, size)
    return stamp


@lru_cache(maxsize=4)
def ball_core(size, hot):
    radius = size * 3
    center = (radius + 8, radius + 8)
    sprite = pygame.Surface((center[0] * 2, center[1] * 2), pygame.SRCALPHA)
    pygame.draw.circle(sprite, "#FFA353" if hot else "#77DCFF", center, radius + 3)
    pygame.draw.circle(sprite, "#B63321" if hot else "#8DDAFF", center, radius)
    x, y = center
    if hot:
        pygame.draw.circle(sprite, "#FFE0A0", center, radius, 4)
        ridge = [(x - radius // 2, y - radius // 2), (x, y - 5), (x - 6, y + 6), (x + radius // 2, y + radius // 2)]
        pygame.draw.lines(sprite, "#FFD085", False, ridge, 3)
    pygame.draw.circle(sprite, "#FFF4CD" if hot else WHITE, (x - 8, y - 8), 5)
    return pygame.transform.smoothscale(sprite, (size * 2 + 5, size * 2 + 5))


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
    core = ball_core(size, hot)
    screen.blit(core, core.get_rect(center=center))


@lru_cache(maxsize=1)
def score_font():
    return pygame.font.SysFont("bahnschrift", 50, bold=True, italic=True)


def draw(screen, arena, fonts, player, bot, ball, score, state):
    small, large = fonts
    screen.blit(arena, (0, 0))
    draw_snow(screen, pygame.time.get_ticks())
    draw_paddle(screen, player, "#B8EEFF", "#257CB9")
    draw_paddle(screen, bot, "#FFD8AB", "#B6542B")
    draw_ball(screen, ball, state == "play")
    label(screen, score_font(), str(score["player"]), "#C2EDFF", 408, 60)
    label(screen, score_font(), ":", WHITE, 450, 59)
    label(screen, score_font(), str(score["bot"]), "#FFD1A2", 492, 60)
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
