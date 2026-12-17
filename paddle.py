from collections import deque

import pygame
from winter_view import WIDTH, HEIGHT, TOP, BOTTOM, build_arena, draw

PAD_W, PAD_H = 15, 108
RADIUS = 9
TARGET = 5
FPS = 60
STEP_MS = 1000 / FPS


def clamp(value, low, high):
    return max(low, min(value, high))


def reset_ball(ball, direction):
    ball.update(x=WIDTH / 2, y=(TOP + BOTTOM) / 2,
                vx=5 * direction, vy=2, hits=0, trail=deque(maxlen=8))


def move_ball(ball, player, bot):
    old_x = ball["x"]
    ball["trail"].append((old_x, ball["y"]))
    ball["x"] += ball["vx"]
    ball["y"] += ball["vy"]
    if ball["y"] < TOP + RADIUS or ball["y"] > BOTTOM - RADIUS:
        ball["y"] = clamp(ball["y"], TOP + RADIUS, BOTTOM - RADIUS)
        ball["vy"] = -ball["vy"]

    for pad, direction in ((player, 1), (bot, -1)):
        face = pad.right + RADIUS if direction == 1 else pad.left - RADIUS
        crossed = old_x >= face >= ball["x"] if direction == 1 else old_x <= face <= ball["x"]
        on_pad = pad.top - RADIUS <= ball["y"] <= pad.bottom + RADIUS
        if crossed and on_pad:
            ball["x"] = face
            ball["hits"] += 1
            speed = 5 + min(ball["hits"], 4)
            if ball["hits"] >= 4:
                speed += 2
            ball["vx"] = speed * direction
            offset = (ball["y"] - pad.centery) / (PAD_H / 2)
            ball["vy"] = 6 * clamp(offset, -1, 1)
            break

    if ball["x"] + RADIUS < 0:
        return "bot"
    if ball["x"] - RADIUS > WIDTH:
        return "player"
    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Зимний падл")
    arena = build_arena()
    clock = pygame.time.Clock()
    fonts = (pygame.font.SysFont("arial", 19), pygame.font.SysFont("arial", 36, bold=True))
    player = pygame.Rect(42, 0, PAD_W, PAD_H)
    bot = pygame.Rect(WIDTH - 42 - PAD_W, 0, PAD_W, PAD_H)
    player.centery = bot.centery = (TOP + BOTTOM) // 2
    score = {"player": 0, "bot": 0}
    ball = {}
    reset_ball(ball, 1)
    state = "serve"
    running = True

    pending_ms = 0
    while running:
        elapsed = min(clock.tick(FPS), 50)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    if state in ("serve", "pause"):
                        state = "play"
                    elif state == "play":
                        state = "pause"
                elif event.key == pygame.K_r:
                    score = {"player": 0, "bot": 0}
                    player.centery = bot.centery = (TOP + BOTTOM) // 2
                    reset_ball(ball, 1)
                    state = "serve"

        if state == "play":
            pending_ms += elapsed
        else:
            pending_ms = 0
        keys = pygame.key.get_pressed()
        while state == "play" and pending_ms >= STEP_MS:
            pending_ms -= STEP_MS
            step = 7 * (keys[pygame.K_DOWN] - keys[pygame.K_UP])
            player.y = clamp(player.y + step, TOP, BOTTOM - PAD_H)
            gap = round(ball["y"]) - bot.centery
            bot.y = clamp(bot.y + clamp(gap, -3, 3), TOP, BOTTOM - PAD_H)
            winner = move_ball(ball, player, bot)
            if winner is not None:
                score[winner] += 1
                if score[winner] == TARGET:
                    state = "end"
                else:
                    reset_ball(ball, -1 if winner == "player" else 1)
                    state = "serve"

        draw(screen, arena, fonts, player, bot, ball, score, state)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
