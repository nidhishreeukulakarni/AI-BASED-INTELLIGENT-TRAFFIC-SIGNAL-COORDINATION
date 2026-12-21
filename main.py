"""main.py - Window, drawing, dashboard and keyboard controls. Run: python main.py"""
import sys
import pygame
import config as C
from simulation import Simulation, compare
from traffic_controller import CYCLE

WHITE, GREY, ACCENT = (235, 238, 245), (145, 155, 175), (90, 200, 250)
LIGHTS = {"red": (240, 70, 70), "yellow": (250, 200, 50), "green": (60, 220, 110)}


def text(screen, fonts, msg, x, y, color=WHITE, size="s"):
    screen.blit(fonts[size].render(msg, True, color), (x, y))


def draw_road(screen):
    screen.fill((34, 70, 48))
    h = C.ROAD_HALF
    asphalt = (55, 58, 66)
    pygame.draw.rect(screen, asphalt, (0, C.CY - h, C.SIM_W, 2 * h))
    for x in C.JUNCTION_X:
        pygame.draw.rect(screen, asphalt, (x - h, 0, 2 * h, C.SIM_H))
    for p in range(0, C.SIM_W, 30):          # dashed centre lines
        if all(abs(p + 8 - x) > h + 10 for x in C.JUNCTION_X):
            pygame.draw.line(screen, (220, 190, 80), (p, C.CY), (p + 16, C.CY), 2)
    for x in C.JUNCTION_X:
        for p in range(0, C.SIM_H, 30):
            if abs(p + 8 - C.CY) > h + 10:
                pygame.draw.line(screen, (220, 190, 80), (x, p), (x, p + 16), 2)


def draw_signals(screen, fonts, sim):
    h = C.ROAD_HALF
    for j, x in enumerate(C.JUNCTION_X):
        jn = sim.controller.junctions[j]
        for axis in ("EW", "NS"):
            state = jn.light(axis)
            for d in (1, -1):
                stop = C.stop_line(axis, d, j)
                if axis == "EW":   # stop line across this lane, lamp at the kerb
                    pygame.draw.line(screen, WHITE, (stop, C.CY), (stop, C.CY - d * h), 3)
                    pos = (stop, C.CY - d * (h + 14))
                else:
                    pygame.draw.line(screen, WHITE, (x, stop), (x + d * h, stop), 3)
                    pos = (x + d * (h + 14), stop)
                pygame.draw.circle(screen, (15, 15, 18), pos, 11)
                pygame.draw.circle(screen, LIGHTS[state], pos, 8)
        main = jn.light("EW")
        text(screen, fonts, f"J{j + 1} main {main.upper()} {jn.countdown():.0f}s",
             x + h + 8, C.CY + h + 30, LIGHTS[main])
        text(screen, fonts, f"offset {jn.offset:.1f}s", x + h + 8, C.CY + h + 48)
        text(screen, fonts, jn.status, x + h + 8, C.CY + h + 66,
             LIGHTS["green" if jn.status == "SYNCED" else "yellow"])


def draw_panel(screen, fonts, sim, paused, speed, results):
    x = C.SIM_W + 16
    ctl = sim.controller
    wave = sim.mode == "Coordinated"
    col = LIGHTS["green" if wave else "red"]
            elif e.key == pygame.K_UP:
                speed = min(8, speed * 2)
            elif e.key == pygame.K_DOWN:
                speed = max(1, speed // 2)
            elif e.key == pygame.K_c:
                text(screen, fonts, "Calculating comparison...", 20, 20, WHITE, "b")
                pygame.display.flip()
                results = compare(sim.level)
        if not paused:
            for _ in range(speed):
                sim.step()
        draw_road(screen)
        for v in sim.vehicles():
            v.draw(screen)
        draw_signals(screen, fonts, sim)
        draw_panel(screen, fonts, sim, paused, speed, results)
        pygame.display.flip()
        clock.tick(round(1 / C.DT))


if __name__ == "__main__":
    main()
