import math
from pathlib import Path
from functools import lru_cache
import pygame

WIDTH, HEIGHT = 1120, 630
TOP, BOTTOM = 55, 574
BLUE, GOLD = "#ACECFF", "#FFD29A"
WHITE = "#FFF8EA"


def load_scene():
    path = Path(__file__).parent / "assets" / "rink.png"
    image = pygame.image.load(str(path)).convert()
    scene = pygame.transform.smoothscale(image, (WIDTH, HEIGHT))
    glass = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.rect(glass, (3, 14, 33, 39), (40, TOP, 1040, BOTTOM - TOP), border_radius=32)
    for y in range(102, BOTTOM - 14, 25):
        pygame.draw.line(glass, (255, 219, 171, 118), (560, y), (560, y + 10), 2)
    scene.blit(glass, (0, 0))
    return scene


@lru_cache(maxsize=96)
def lettering(message, size, color):
    font = pygame.font.SysFont("segoeui", size, bold=True)
    return font.render(message, True, color)


def label(screen, message, size, color, x, y):
    stamp = lettering(message, size, color)
    screen.blit(stamp, stamp.get_rect(center=(x, y)))


@lru_cache(maxsize=40)
def glow(r, color):
    sprite = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
    for i in range(r, 0, -1):
        opacity = int(185 * (1 - i / r) ** 2)
        pygame.draw.circle(sprite, (*color, opacity), (r, r), i)
    return sprite


@lru_cache(maxsize=2)
def paddle(blue):
    rim = BLUE if blue else GOLD
    fill = "#247BC7" if blue else "#CB501F"
    sprite = pygame.Surface((144, 432), pygame.SRCALPHA)
    body = pygame.Rect(42, 30, 60, 372)
    for spread in range(48, 0, -2):
        tint = (*pygame.Color(rim)[:3], (49 - spread) * 2)
        pygame.draw.rect(sprite, tint, body.inflate(spread, spread), border_radius=32)
    pygame.draw.rect(sprite, fill, body, border_radius=29)
    pygame.draw.rect(sprite, rim, body, 6, border_radius=29)
    pygame.draw.line(sprite, WHITE, (54, 72), (54, 359), 4)
    for y in (30, 354):
        cap = pygame.Rect(30, y, 84, 48)
        pygame.draw.rect(sprite, fill, cap, border_radius=24)
        pygame.draw.rect(sprite, rim, cap, 6, border_radius=24)
    for angle in range(0, 180, 60):
        delta = pygame.Vector2(20, 0).rotate(angle)
        pygame.draw.line(sprite, WHITE, (72, 216) - delta, (72, 216) + delta, 4)
    return pygame.transform.smoothscale(sprite, (48, 144))


@lru_cache(maxsize=4)
def core(r, hot):
    side = (r + 2) * 6
    image = pygame.Surface((side, side), pygame.SRCALPHA)
    c = side // 2
    dark = pygame.Color("#9D2213" if hot else "#147AB8")
    light = pygame.Color("#FFAD38" if hot else "#DEF9FF")
    for i in range(3 * r, 0, -1):
        t = 1 - i / (3 * r)
        pos = (c - int(t * r), c - int(t * r))
        pygame.draw.circle(image, dark.lerp(light, t), pos, i)
    pygame.draw.circle(image, WHITE, (c, c), 3 * r, 4)
    pygame.draw.circle(image, WHITE, (c - r, c - r), 5)
    return pygame.transform.smoothscale(image, (side // 3, side // 3))


def draw_ball(screen, ball):
    center = (round(ball["x"]), round(ball["y"]))
    hot = ball["hits"] >= 4
    color = (255, 92, 12) if hot else (56, 187, 255)
    last = center
    for age, point in enumerate(reversed(ball["trail"])):
        radius = (27 if hot else 18) - age
        spark = glow(radius, color)
        screen.blit(spark, spark.get_rect(center=point))
        if hot:
            pygame.draw.line(screen, "#FF7723", last, point, 10 - age)
            pygame.draw.aaline(screen, "#FFEC97", last, point)
            offset = (age + 4) * (-1 if age % 2 else 1)
            pygame.draw.aaline(screen, GOLD, point, (point[0] + 4, point[1] + offset / 2))
        last = point
    halo = glow(ball["radius"] + 23, color)
    screen.blit(halo, halo.get_rect(center=center))
    image = core(ball["radius"], hot)
    screen.blit(image, image.get_rect(center=center))
    if ball["flash"]:
        x, y = ball["impact"]
        distance = (13 - ball["flash"]) * 3
        for i in range(8):
            angle = i * math.pi / 4
            ray = pygame.Vector2(math.cos(angle), math.sin(angle))
            start = pygame.Vector2(x, y) + ray * distance
            pygame.draw.aaline(screen, GOLD, start, start + ray * ball["flash"])


def render(screen, scene, left, right, ball, score, state, mode):
    screen.blit(scene, (0, 0))
    time = pygame.time.get_ticks()
    for i in range(34):
        x = (137 * i + time // 65) % WIDTH
        y = (73 * i + time // (24 + i % 12)) % HEIGHT
        if y > 94:
            pygame.draw.circle(screen, "#7799B9", (x, y), 1)
    for pad, blue in ((left, True), (right, False)):
        sprite = paddle(blue)
        screen.blit(sprite, sprite.get_rect(center=pad.center))
    label(screen, str(score[0]), 45, BLUE, 507, 45)
    label(screen, ":", 36, WHITE, 560, 43)
    label(screen, str(score[1]), 45, GOLD, 613, 45)
    if state == "play":
        draw_ball(screen, ball)
        return
    if state == "pause":
        label(screen, "Пауза", 43, WHITE, 560, 235)
        label(screen, "Пробел, чтобы продолжить", 21, BLUE, 560, 294)
    elif state == "end":
        title = "Победа!" if score[0] > score[1] else "Компьютер выиграл"
        if mode == 2:
            title = "Победа синих" if score[0] > score[1] else "Победа золотых"
        label(screen, title, 44, WHITE, 560, 233)
        label(screen, "R   Новый матч", 21, GOLD, 560, 296)
    else:
        solo = mode == 1
        label(screen, "1   С компьютером", 21, WHITE if solo else "#91A8C2", 435, 201)
        label(screen, "2   Вдвоём", 21, GOLD if not solo else "#91A8C2", 702, 201)
        label(screen, "Пробел для подачи", 40, WHITE, 560, 265)
        keys = "Стрелки вверх и вниз" if solo else "Слева W и S     Справа ↑ и ↓"
        label(screen, keys, 20, BLUE, 560, 321)
