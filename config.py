"""
config.py - All shared constants for the Adaptive Traffic Light project.

Keeping every number in ONE file means you can explain (and tweak) the
whole simulation from here without hunting through the code.
Units: pixels (px), seconds (s). Speeds are px/s.
"""

# ------------------------------------------------------------------ window
SIM_W, SIM_H = 960, 720          # simulation area (left side of the window)
WIN_W, WIN_H = 1280, 720         # full window (simulation + dashboard)

# ------------------------------------------------------------ road layout
CY = 360                         # y-coordinate of the main (horizontal) road
JUNCTION_X = [220, 500, 780]     # x-coordinates of junction 1, 2, 3
NUM_JUNCTIONS = len(JUNCTION_X)
ROAD_HALF = 30                   # half road width (road = 60 px, 2 lanes)
LANE_OFFSET = 15                 # distance of a lane centre from road centre
STOP_OFFSET = ROAD_HALF + 8      # stop line distance from junction centre
APPROACH_ZONE = 420.0            # vehicles this close to a stop line are "at the junction"
EMERGENCY_RANGE = 350.0          # distance at which an ambulance is detected

# ------------------------------------------------------------ simulation
DT = 1.0 / 30.0                  # simulation time step (s)
DEFAULT_SEED = 42                # same seed => same traffic in both modes (fair comparison)

# --------------------------------------------------------------- vehicles
V_MIN, V_MAX = 70.0, 90.0        # each vehicle gets a random top speed in this range
ACCEL = 90.0                     # acceleration (px/s^2)
COMFORT_DECEL = 150.0            # braking used to plan stops (px/s^2)
HARD_DECEL = 400.0               # maximum braking (px/s^2)
MIN_GAP = 6.0                    # bumper-to-bumper gap in a queue (px)
VEH_LEN = 22.0
EMERGENCY_LEN = 30.0
WAIT_SPEED = 10.0                # speed below this => vehicle is "waiting"
MOVING_SPEED = 30.0              # speed above this => vehicle is "moving" again
SPAWN_MARGIN = 200.0             # vehicles are created this far outside the screen

# ---------------------------------------------------------------- signals
YELLOW_TIME = 3.0
ALL_RED_TIME = 1.0
FIXED_GREEN = 30.0               # Traditional mode: fixed green for each phase
MIN_GREEN = 10.0                 # AI mode: shortest allowed green
MAX_GREEN = 60.0                 # AI mode: longest allowed green

# ------------------------------------------------------------- green wave
WAVE_SPEED = 72.0                # typical cruising speed used to compute travel time
TRAVEL_TIME = [(JUNCTION_X[i + 1] - JUNCTION_X[i]) / WAVE_SPEED
               for i in range(NUM_JUNCTIONS - 1)]   # seconds between junctions
WAVE_CROSS_QUEUE_LIMIT = 12      # do not cut the cross-road green if its queue is bigger

# ----------------------------------------------------------------- demand
# Average vehicles per second entering each lane at "Moderate" traffic.
DEMAND = {
    ("EW", 1): 0.26,    # main road, eastbound
    ("EW", -1): 0.20,   # main road, westbound
    ("NS", 1): 0.11,    # cross roads, southbound
    ("NS", -1): 0.11,   # cross roads, northbound
}
LEVELS = {1: ("Light", 0.6), 2: ("Moderate", 1.0), 3: ("Heavy", 1.4)}

CAR_COLORS = [(86, 156, 214), (156, 220, 254), (206, 145, 120), (181, 206, 168),
              (220, 220, 170), (197, 134, 192), (240, 240, 240), (120, 200, 200)]


def stop_line(axis, direction, j):
    """Coordinate (along the direction of travel) of the stop line of junction j."""
    if axis == "EW":
        x = JUNCTION_X[j]
        return x - STOP_OFFSET if direction == 1 else x + STOP_OFFSET
    return CY - STOP_OFFSET if direction == 1 else CY + STOP_OFFSET
