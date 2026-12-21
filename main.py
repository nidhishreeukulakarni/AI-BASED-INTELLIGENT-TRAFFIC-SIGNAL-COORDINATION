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

