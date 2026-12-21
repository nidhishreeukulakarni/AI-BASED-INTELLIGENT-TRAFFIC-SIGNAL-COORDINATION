# AI-Based Intelligent Traffic Signal Coordination System Using Green Wave Optimization

## Run (Windows, VS Code)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python main.py

Keys: M independent/coordinated, F fuzzy on/off, C compare, 1/2/3 traffic,
SPACE pause, UP/DOWN speed, R reset, ESC quit.

## Two separate components
| | Green Wave coordination | Fuzzy adaptive control |
|---|---|---|
| Decides | when each junction's cycle starts | how the green is shared |
| Looks at | distance and speed | queue length and waiting time |

- **Travel time** = distance / speed = 280 px / 72 px/s = 3.9 s.
- **Cycle length** = 50 s at every junction: main green + 3 yellow + 1 all-red + cross green + 3 yellow + 1 all-red. So 42 s of green is shared.
- **Offset** = travel time from junction 1, modulo the cycle: 0, 3.9, 7.8 s.
- **Phase synchronisation:** main green at junction j starts at offset + n x 50 s. A common cycle keeps the offsets from drifting.
- **Fuzzy split:** Mamdani inference (fuzzification, 9 rules with min, max aggregation, centroid) gives a requested green for each road. The 42 s is divided in that ratio, so the cycle and offsets stay unchanged.
- **Traffic conditions:** SYNCED means the normal split. If more than 12 vehicles queue on the cross road, the status is ADJUSTED and the main green is capped.
- **Independent mode:** same cycle and equal split, but unrelated offsets (0, 29, 13 s), chosen by hand.

## Limits
The wave is designed for eastbound traffic. Vehicles do not turn. A safety check holds a new green until the junction is empty.
