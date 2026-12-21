"""simulation.py - Spawns traffic, moves vehicles and collects statistics."""
import random
import pygame
import config as C
from vehicle import Vehicle
from traffic_controller import TrafficController


class Simulation:
    def __init__(self, mode="Coordinated", level=2, seed=C.DEFAULT_SEED, fuzzy=True):
        self.mode, self.level = mode, level
        self.controller = TrafficController(mode, fuzzy)
        self.rng = random.Random(seed)   # same seed => same arrivals in both modes
        self.lanes = {}                  # (axis, direction, road) -> vehicles, front first
        for d in (1, -1):
            self.lanes[("EW", d, None)] = []
            for j in range(C.NUM_JUNCTIONS):
                self.lanes[("NS", d, j)] = []
        self.backlog = {k: [] for k in self.lanes}   # waiting off-screen
        self.time = 0.0
        self.created = self.finished = 0
        self.total_wait = self.queue_sum = 0.0
        self.steps = 0
        self.stops = self.main_stops = self.main_created = 0

    def vehicles(self):
        return [v for lane in self.lanes.values() for v in lane]

    def _spawn(self, dt):
        factor = C.LEVELS[self.level][1]
        for key, lane in self.lanes.items():
            axis, d, road = key
            if self.rng.random() < C.DEMAND[(axis, d)] * factor * dt:
                vmax = self.rng.uniform(C.V_MIN, C.V_MAX)
                color = self.rng.choice(C.CAR_COLORS)
                self.backlog[key].append(Vehicle(axis, d, road, vmax, color))
                self.created += 1
                self.main_created += axis == "EW"
            if self.backlog[key]:
                new = self.backlog[key][0]
                if not lane or lane[-1].s - lane[-1].length - C.MIN_GAP > new.s:
                    lane.append(self.backlog[key].pop(0))
            for v in self.backlog[key]:
                v.total_wait += dt
                self.total_wait += dt

    def queue_of(self, j, axis):
        """Waiting vehicles approaching junction j on this axis, and average wait."""
        waits = []
        for v in self.vehicles():
            if v.axis == axis and v.waiting:
                nj, dist = v.next_stop()
                if nj == j and dist <= C.APPROACH_ZONE:
                    waits.append(v.wait)
        return len(waits), (sum(waits) / len(waits) if waits else 0.0)

    def count_at(self, j):
        total = 0
        for v in self.vehicles():
            nj, dist = v.next_stop()
            if nj == j and dist <= C.APPROACH_ZONE:
                total += 1
        return total

    def box_clear(self, j):
        h, x = C.ROAD_HALF, C.JUNCTION_X[j]
        box = pygame.Rect(x - h, C.CY - h, 2 * h, 2 * h)
        return not any(v.rect().colliderect(box) for v in self.vehicles())

    def step(self, dt=C.DT):
        self.time += dt
        self._spawn(dt)
        self.controller.update(dt, self.queue_of, self.box_clear)
        queued = sum(len(b) for b in self.backlog.values())
        for lane in self.lanes.values():
            leader = None
            for v in lane:
                before, stops = v.total_wait, v.stops
                v.update(dt, leader, self.controller.signal)
                self.total_wait += v.total_wait - before
                queued += v.waiting
                self.stops += v.stops - stops
                if v.axis == "EW":
                    self.main_stops += v.stops - stops
                leader = v
            while lane and lane[0].s > lane[0].end:
                lane.pop(0)
                self.finished += 1
        self.queue_sum += queued
        self.steps += 1

    def avg_wait(self):
        return self.total_wait / max(1, self.created)

    def stops_per_vehicle(self):
        return self.stops / max(1, self.created)

    def main_stops_per_vehicle(self):
        return self.main_stops / max(1, self.main_created)


SETUPS = (("Independent", "Independent", False),
          ("Wave only", "Coordinated", False),
          ("Wave+Fuzzy", "Coordinated", True))


def compare(level, seconds=600):
    """Run all three set-ups on identical traffic, without graphics."""
    results = {}
    for name, mode, fuzzy in SETUPS:
        sim = Simulation(mode, level, fuzzy=fuzzy)
        for _ in range(int(seconds / C.DT)):
            sim.step()
        results[name] = (sim.avg_wait(), sim.stops_per_vehicle(),
                         sim.main_stops_per_vehicle(), sim.finished)
    return results
