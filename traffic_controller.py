"""traffic_controller.py - Two cooperating parts:
   GreenWaveCoordinator : common cycle + offsets (WHEN each cycle starts)
   Fuzzy controller     : green split inside the cycle (HOW LONG each road gets)
"""
import config as C
from fuzzy_logic import FuzzyGreenTimeController

CYCLE = 50.0                                   # same cycle at every junction
LOST = 2 * (C.YELLOW_TIME + C.ALL_RED_TIME)    # 8 s per cycle
GREEN_TOTAL = CYCLE - LOST                     # 42 s shared by the two roads
INDEPENDENT_OFFSETS = [0.0, 29.0, 13.0]        # unrelated timers


class GreenWaveCoordinator:
    """offset(j) = travel time from junction 1 to j, modulo the cycle."""

    def __init__(self):
        self.offsets = [sum(C.TRAVEL_TIME[:j]) % CYCLE for j in range(C.NUM_JUNCTIONS)]

    def split(self, want_main, want_cross, cross_queue):
        """Turn two fuzzy requests into a main-road green that fits the cycle."""
        main = GREEN_TOTAL * want_main / (want_main + want_cross)
        status = "SYNCED"
        if cross_queue > C.WAVE_CROSS_QUEUE_LIMIT:   # protect the side road
            main = min(main, GREEN_TOTAL / 2 - 4)
            status = "ADJUSTED"
        return max(C.MIN_GREEN, min(GREEN_TOTAL - C.MIN_GREEN, main)), status


class Junction:
    def __init__(self, offset):
        self.offset = offset
        self.main_green = GREEN_TOTAL / 2
        self.want = {"EW": GREEN_TOTAL / 2, "NS": GREEN_TOTAL / 2}
        self.axis, self.stage, self.left = "NS", "allred", 0.0
        self.held = False            # safety: waiting for the junction to empty
        self.status = "INDEPENDENT"
        self.info = None

    def phase(self, t):
        """(axis, stage, seconds left) at time t. Only one axis is ever non-red."""
        x = (t - self.offset) % CYCLE
        g1, y, r = self.main_green, C.YELLOW_TIME, C.ALL_RED_TIME
        for end, axis, stage in ((g1, "EW", "green"), (g1 + y, "EW", "yellow"),
                                 (g1 + y + r, "EW", "allred"),
                                 (CYCLE - y - r, "NS", "green"),
                                 (CYCLE - r, "NS", "yellow"), (CYCLE, "NS", "allred")):
            if x < end:
                return axis, stage, end - x

    def light(self, axis):
        if axis != self.axis or self.stage == "allred" or self.held:
            return "red"
        return self.stage

    def countdown(self):
        """Seconds until the MAIN road light changes."""
        if self.axis == "EW" and self.stage != "allred":
            return self.left
        to_cycle_end = self.left
        if self.axis == "EW":                      # all-red after main road
            to_cycle_end += CYCLE - self.main_green - C.YELLOW_TIME - C.ALL_RED_TIME
        elif self.stage == "green":
            to_cycle_end += C.YELLOW_TIME + C.ALL_RED_TIME
        elif self.stage == "yellow":
            to_cycle_end += C.ALL_RED_TIME
        return to_cycle_end


class TrafficController:
    def __init__(self, mode, fuzzy=True):
        self.mode = mode                  # "Independent" or "Coordinated"
        self.use_fuzzy = fuzzy and mode == "Coordinated"
        self.fuzzy = FuzzyGreenTimeController()
        self.wave = GreenWaveCoordinator()
        offsets = self.wave.offsets if mode == "Coordinated" else INDEPENDENT_OFFSETS
        self.junctions = [Junction(o) for o in offsets]
        self.time = 0.0

    def signal(self, j, axis):
        return self.junctions[j].light(axis)

    def update(self, dt, demand_of, box_clear):
        self.time += dt
        for j, jn in enumerate(self.junctions):
            axis, stage, left = jn.phase(self.time)
            if axis != jn.axis:           # a new phase begins
                jn.held = True
                if self.mode == "Coordinated":
                    jn.status = "SYNCED"
                if self.use_fuzzy:
                    queue, wait = demand_of(j, axis)
                    jn.want[axis], jn.info = self.fuzzy.compute(queue, wait)
                    if axis == "EW":      # new cycle: choose this cycle's split
                        jn.main_green, jn.status = self.wave.split(
                            jn.want["EW"], jn.want["NS"], demand_of(j, "NS")[0])
                        axis, stage, left = jn.phase(self.time)
                elif self.mode == "Coordinated":
                    jn.status = "SYNCED"
            if jn.held and box_clear(j):
                jn.held = False
            jn.axis, jn.stage, jn.left = axis, stage, left
