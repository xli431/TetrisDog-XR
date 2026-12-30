"""TetrisDog XR: reconstruct the 192 scripted crossing decisions from visibility masks.
This evaluates supervisory logic, not geometric rendering or human decisions.
Python 3.9+, no packages. Run python3 crossing.py or use --csv path.csv.
"""
import argparse
import csv
from collections import Counter
from itertools import product

ALL = 0b111
# Bit 0 denotes checkpoint 1. The screen hides point 2. The edge hides point 1.
VISIBILITY = {"live": ALL, "lag": ALL, "screen": 0b101, "edge": 0b110,
              "repeat": ALL, "unlinked": ALL}
BAY = ("live", "lag", "unlinked", "offline")


def evidence(mode, occupied, bay=False):
    """Return usable coverage and observed occupancy, with stale reports removed."""
    if mode not in ("live", "edge", "screen"):
        return 0, 0
    visible = ALL if bay else VISIBILITY[mode]
    return visible, occupied & visible


def decision(visible, observed):
    if observed:
        return "blocked"
    if visible == ALL:
        return "clear"
    return "unknown"


def crossing(mode, second, mask):
    a, x = evidence(mode, mask)
    prior = decision(a, x)
    ask = prior == "unknown"
    b, y = evidence(second, mask, True)
    both = decision(a | b, x | y)
    return dict(onboard=mode, bay=second, occupied_mask=mask, prior=prior,
                request=int(ask), selective=both if ask else prior, always=both)


def run():
    rows = [crossing(*args) for args in product(VISIBILITY, BAY, range(8))]
    counts = Counter(r["selective"] for r in rows)
    assert len(rows) == 192 and counts == dict(clear=9, blocked=99, unknown=84)
    assert sum(r["request"] for r in rows) == 112
    assert all(r["selective"] == r["always"] for r in rows)
    assert all(r["occupied_mask"] == 0 or r["selective"] != "clear" for r in rows)
    assert sum(r["occupied_mask"] == 0 and r["selective"] != "clear" for r in rows) == 15
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv")
    args = parser.parse_args()
    results = run()
    print("192/192 agree. 112 vs 192 requests. 9 clear, 99 blocked, 84 unresolved.")
    print("15/24 empty crossings held. Shared scene, valid observations assumed truthful.")
    if args.csv:
        with open(args.csv, "x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=results[0])
            writer.writeheader()
            writer.writerows(results)
