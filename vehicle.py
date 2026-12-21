"""vehicle.py - One car: moves straight, follows the car ahead, obeys signals."""
import math
import pygame
import config as C


class Vehicle:
    def __init__(self, axis, direction, road, vmax, color):
        self.axis, self.direction, self.road = axis, direction, road  # road: NS junction index
        self.vmax = self.speed = vmax
        self.color = color
        self.length = C.VEH_LEN
        # s = distance along the direction of travel (always increases)
        size = C.SIM_W if axis == "EW" else C.SIM_H
        self.s = -C.SPAWN_MARGIN if direction == 1 else -(size + C.SPAWN_MARGIN)
        self.end = size + self.length if direction == 1 else self.length
        self.wait = 0.0          # length of the current wait
        self.total_wait = 0.0    # whole trip
        self.waiting = False
        self.stops = 0

    def stop_s(self, j):
        return C.stop_line(self.axis, self.direction, j) * self.direction

    def next_stop(self):
        """(junction index, distance to its stop line) or (None, None)."""
        junctions = range(C.NUM_JUNCTIONS) if self.axis == "EW" else [self.road]
        ahead = [(self.stop_s(j) - self.s, j) for j in junctions
                 if self.stop_s(j) - self.s >= -0.5]
        if not ahead:
            return None, None
        dist, j = min(ahead)
        return j, dist

    def update(self, dt, leader, signal_of):
        room = float("inf")
        if leader:
            room = leader.s - leader.length - C.MIN_GAP - self.s
        j, dist = self.next_stop()
        if j is not None:
            light = signal_of(j, self.axis)
            can_stop = self.speed ** 2 / (2 * C.COMFORT_DECEL) <= dist + 0.5
            # keep clear: do not enter the box unless there is space beyond it
            blocked = (leader is not None and leader.speed < C.MOVING_SPEED and
                       room < dist + 2 * C.STOP_OFFSET + self.length)
            if light == "red" or (light == "yellow" and can_stop) or (blocked and can_stop):
                room = min(room, dist)
        room = max(room, 0.0)
        target = min(self.vmax, math.sqrt(2 * C.COMFORT_DECEL * room))
        speed = min(target, self.speed + C.ACCEL * dt)
        move = min(speed * dt, room)          # never pass a stop point
        self.s += move
        self.speed = move / dt

        if self.speed < C.WAIT_SPEED:
            self.stops += not self.waiting
            self.waiting = True
        elif self.speed > C.MOVING_SPEED:
            self.waiting, self.wait = False, 0.0
        if self.waiting:
            self.wait += dt
            self.total_wait += dt

    def rect(self):
        front = self.s * self.direction
        back = front - self.length * self.direction
        lo = min(front, back)
        if self.axis == "EW":      # left-hand traffic
            y = C.CY - self.direction * C.LANE_OFFSET
            return pygame.Rect(round(lo), y - 7, int(self.length), 14)
        x = C.JUNCTION_X[self.road] + self.direction * C.LANE_OFFSET
        return pygame.Rect(x - 7, round(lo), 14, int(self.length))

    def draw(self, screen):
        r = self.rect()
        pygame.draw.rect(screen, self.color, r, border_radius=4)
        glass = r.inflate(-12, -4) if self.axis == "EW" else r.inflate(-4, -12)
        pygame.draw.rect(screen, (40, 50, 65), glass, border_radius=2)
        if self.waiting:           # brake lights
            back = (self.s - self.length + 2) * self.direction
            pos = (back, r.centery) if self.axis == "EW" else (r.centerx, back)
            pygame.draw.circle(screen, (255, 40, 40), (round(pos[0]), round(pos[1])), 3)
