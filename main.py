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
    pygame.draw.rect(screen, (20, 24, 34), (C.SIM_W, 0, C.WIN_W - C.SIM_W, C.WIN_H))
    text(screen, fonts, "Green Wave Coordination", x, 10, ACCENT, "b")
    text(screen, fonts, "COORDINATED" if wave else "INDEPENDENT signals", x, 38, col, "b")
    text(screen, fonts, f"Green Wave: {'ON' if wave else 'OFF'}   "
         f"Fuzzy: {'ON' if ctl.use_fuzzy else 'OFF'}", x, 66, col)
    text(screen, fonts, f"Traffic: {C.LEVELS[sim.level][0]}  {speed}x  "
         f"{'PAUSED' if paused else ''}", x, 84)
    for i, row in enumerate((f"Sim time         {sim.time:7.0f} s",
                             f"Avg waiting      {sim.avg_wait():7.1f} s",
                             f"Stops/vehicle    {sim.stops_per_vehicle():7.2f}",
                             f"Main-road stops  {sim.main_stops_per_vehicle():7.2f}",
                             f"Throughput       {sim.finished:7d} veh")):
        text(screen, fonts, row, x, 108 + i * 18)

    text(screen, fonts, "       count queue density", x, 204, GREY)
    for j in range(C.NUM_JUNCTIONS):
        n = sim.count_at(j)
        q = sim.queue_of(j, "EW")[0] + sim.queue_of(j, "NS")[0]
        level, c = (("Low", "green") if n < 8 else
                    ("Medium", "yellow") if n < 16 else ("High", "red"))
        text(screen, fonts, f"J{j + 1}     {n:5d} {q:5d}", x, 222 + j * 18)
        text(screen, fonts, level, x + 170, 222 + j * 18, LIGHTS[c])

    text(screen, fonts, "MAIN-ROAD GREEN, NEXT 60 s", x, 284, GREY)
    for j, jn in enumerate(ctl.junctions):
        y = 306 + j * 22
        text(screen, fonts, f"J{j + 1}", x, y)
        for t in range(60):
            on = (ctl.time + t - jn.offset) % CYCLE < jn.main_green
            pygame.draw.rect(screen, LIGHTS["green"] if on else (90, 40, 45),
                             (x + 30 + t * 4, y, 4, 15))
    text(screen, fonts, f"cycle {CYCLE:.0f}s, travel J to J {C.TRAVEL_TIME[0]:.1f}s", x, 374, GREY)
    for j, jn in enumerate(ctl.junctions):
        text(screen, fonts, f"J{j + 1} green split: main {jn.main_green:.0f}s / cross "
             f"{CYCLE - 8 - jn.main_green:.0f}s", x, 396 + j * 18)

    text(screen, fonts, "COMPARISON (600 s, same traffic)", x, 460, GREY)
    if results:
        text(screen, fonts, "           wait stops main  out", x, 482, GREY)
        for i, (name, r) in enumerate(results.items()):
            text(screen, fonts, f"{name:<11}{r[0]:4.1f} {r[1]:5.2f} {r[2]:4.2f} {r[3]:4d}",
                 x, 502 + i * 20)
    else:
        text(screen, fonts, "Press C to run the comparison", x, 482)

    for i, row in enumerate(("M: mode  F: fuzzy  C: compare",
                             "1/2/3: light/moderate/heavy",
                             "SPACE: pause      UP/DOWN: speed",
                             "R: reset          ESC: quit")):
        text(screen, fonts, row, x, 632 + i * 20, GREY)


def main():
    pygame.init()
    screen = pygame.display.set_mode((C.WIN_W, C.WIN_H), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Intelligent Signal Coordination using Green Wave")
    fonts = {"s": pygame.font.SysFont("consolas", 15),
             "b": pygame.font.SysFont("segoeui", 20, bold=True)}
    clock = pygame.time.Clock()
    sim = Simulation("Coordinated")
    paused, speed, results = False, 1, None

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type != pygame.KEYDOWN:
                continue
            if e.key == pygame.K_SPACE:
                paused = not paused
            elif e.key == pygame.K_m:
                sim = Simulation("Independent" if sim.mode == "Coordinated" else "Coordinated", sim.level)
            elif e.key == pygame.K_f:
                sim = Simulation("Coordinated", sim.level, fuzzy=not sim.controller.use_fuzzy)
            elif e.key == pygame.K_r:
                sim = Simulation(sim.mode, sim.level)
            elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                sim = Simulation(sim.mode, e.key - pygame.K_0)
                results = None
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
