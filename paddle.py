from collections import deque
import pygame
from winter_view import WIDTH, HEIGHT, TOP, BOTTOM, render, load_scene

TARGET = 5
STEP = 1000 / 60
PAD_H = 124


def clamp(value, low, high):
    return max(low, min(value, high))


def serve(direction):
    return dict(x=WIDTH / 2, y=(TOP + BOTTOM) / 2,
                vx=6 * direction, vy=2, hits=0, radius=11,
                trail=deque(maxlen=10), flash=0, impact=None)


def bounce(ball, pad, direction, edge):
    ball["hits"] += 1
    hits = ball["hits"]
    ball["radius"] = 18 if hits % 4 == 2 else 11
    speed = 6 + min(hits, 4)
    if hits >= 4:
        speed += 2
    ball["vx"] = speed * direction
    offset = (ball["y"] - pad.centery) / (PAD_H / 2)
    ball["vy"] = 7 * clamp(offset, -1, 1)
    radius = ball["radius"]
    ball["x"] = edge + direction * radius
    ball["y"] = clamp(ball["y"], TOP + radius, BOTTOM - radius)
    ball["impact"] = (edge, round(ball["y"]))
    ball["flash"] = 12


def move_ball(ball, left, right):
    old_x = ball["x"]
    ball["trail"].append((old_x, ball["y"]))
    ball["x"] += ball["vx"]
    ball["y"] += ball["vy"]
    ball["flash"] = max(0, ball["flash"] - 1)
    r = ball["radius"]
    if ball["y"] < TOP + r or ball["y"] > BOTTOM - r:
        ball["y"] = clamp(ball["y"], TOP + r, BOTTOM - r)
        ball["vy"] = -ball["vy"]

    for pad, direction in ((left, 1), (right, -1)):
        distance = abs(ball["y"] - pad.centery)
        edge = pad.right if direction == 1 else pad.left
        if distance >= PAD_H / 2 - 16:
            edge += 4 * direction
        face = edge + direction * r
        approaching = ball["vx"] * direction < 0
        crossed = (old_x - face) * (ball["x"] - face) <= 0
        if approaching and crossed and distance <= PAD_H / 2 + r:
            bounce(ball, pad, direction, edge)
            break
    if ball["x"] + r < 0:
        return 1
    if ball["x"] - r > WIDTH:
        return 0
    return None


def move_pads(keys, mode, left, right, ball):
    arrows = keys[pygame.K_DOWN] - keys[pygame.K_UP]
    if mode == 2:
        step = 8 * (keys[pygame.K_s] - keys[pygame.K_w])
        other = 8 * arrows
    else:
        step = 8 * arrows
        gap = round(ball["y"]) - right.centery
        other = clamp(gap, -4, 4)
    left.y = clamp(left.y + step, TOP, BOTTOM - PAD_H)
    right.y = clamp(right.y + other, TOP, BOTTOM - PAD_H)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Зимний падл")
    scene = load_scene()
    clock = pygame.time.Clock()
    left = pygame.Rect(88, 0, 20, PAD_H)
    right = pygame.Rect(WIDTH - 108, 0, 20, PAD_H)
    mode = 1
    state = "reset"
    pending = 0
    running = True

    while running:
        elapsed = min(clock.tick(60), 50)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.WINDOWFOCUSLOST and state == "play":
                state = "pause"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    state = "reset"
                elif event.key in (pygame.K_1, pygame.K_2) and state != "play":
                    mode = 1 if event.key == pygame.K_1 else 2
                    state = "reset"
                elif event.key == pygame.K_SPACE:
                    if state in ("serve", "pause"):
                        state = "play"
                    elif state == "play":
                        state = "pause"

        if state == "reset":
            score = [0, 0]
            left.centery = right.centery = (TOP + BOTTOM) // 2
            ball = serve(1)
            state = "serve"
        keys = pygame.key.get_pressed()
        pending = pending + elapsed if state == "play" else 0
        while pending >= STEP and state == "play":
            pending -= STEP
            move_pads(keys, mode, left, right, ball)
            winner = move_ball(ball, left, right)
            if winner is not None:
                score[winner] += 1
                if score[winner] == TARGET:
                    state = "end"
                else:
                    ball = serve(-1 if winner == 0 else 1)
                    state = "serve"
        render(screen, scene, left, right, ball, score, state, mode)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
