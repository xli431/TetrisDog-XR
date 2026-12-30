"""Finite evidence checks for TetrisDog XR. Python 3.9+, standard library."""
import argparse
import csv
import math
from collections import Counter
from itertools import product

ROWS = range(11, 38)
NODES = tuple(range(11, 19)) + tuple(range(28, 38))
TICKETS = tuple(f"N{i:02}" for i in range(1, 19))


def label(u):
    if u in NODES:
        return TICKETS[NODES.index(u)]
    return f"S{u-18:02}" if 19 <= u <= 27 else "---"


def window(u):
    return tuple(label(u + d) for d in (1, 0, -1))


def decide(answers):
    """An empty set is a broken model, never a certificate."""
    possible = set(answers)
    if not possible:
        return "INVALID"
    if len(possible) > 1:
        return "VERIFY"
    return "MATCH" if True in possible else "EXCLUDE"


def ticket_candidates(ticket, centers):
    if ticket not in TICKETS:
        raise ValueError(ticket)
    return decide(ticket in window(u) for u in centers)


# Reduced scoring annotations from 27 intact and 27 center-masked cards.
# Only U29..37 had valid intact responses. Other masked cards with a
# recognizable compute ID showed exactly the ticket below. No model calls.
PARTIAL = {18: "N07", 19: "N08", 28: "N10"}


def masked_hits(u):
    if 29 <= u <= 37:
        return set(window(u)[::2]).intersection(TICKETS)
    return {PARTIAL[u]} if u in PARTIAL else set()


def lookup(ticket, u):
    if ticket in masked_hits(u):
        return "CHECK"
    if not 29 <= u <= 37:
        return "DEFER"
    return "CHECK" if ticket in window(u) else "EXCLUDE"


def rack():
    aligned, shifted = Counter(), Counter()
    for u, ticket in product(ROWS, TICKETS):
        truth = ticket in window(u)
        aligned["possible"] += truth
        aligned["fetch"] += ticket not in masked_hits(u)
        aligned[lookup(ticket, u)] += 1
        aligned["false_exclusion"] += truth and lookup(ticket, u) == "EXCLUDE"
        for v in (u - 1, u + 1):
            if not 29 <= v <= 37:
                continue
            shifted["queries"] += 1
            shifted["possible"] += truth
            shifted["false_exclusion"] += truth and lookup(ticket, v) == "EXCLUDE"
    return dict(aligned), dict(shifted)


def guarded(ticket, observed, radius):
    """Use only the ordered labels and a stipulated registration bound."""
    if radius < 0:
        raise ValueError(radius)
    candidates = [v for v in ROWS if window(v) == observed]
    if len(candidates) != 1:
        return "DEFER"
    if ticket in observed:
        return "CHECK"
    plausible = [u for u in ROWS if abs(u - candidates[0]) <= radius]
    if ticket_candidates(ticket, plausible) == "EXCLUDE":
        return "EXCLUDE"
    return "DEFER"


def sensitivity(shift, radius):
    counts = Counter(queries=0, possible=0, CHECK=0, DEFER=0, EXCLUDE=0, false_exclusion=0)
    for u, t in product(ROWS, TICKETS):
        for v in sorted({u-shift, u+shift}):
            if 29 <= v <= 37:  # selected intact cards, all exactly transcribed
                action = guarded(t, window(v), radius)
                counts[action] += 1
                counts["queries"] += 1
                counts["possible"] += t in window(u)
                counts["false_exclusion"] += action == "EXCLUDE" and t in window(u)
    return dict(counts)


def low_flags(x, cutoff=0.500):
    if len(x) != 24 or not all(math.isfinite(t) and t >= 0 for t in x):
        raise ValueError("Expected 24 finite nonnegative readings")
    return tuple(min(x[(i+d) % 24] for d in (-1, 0, 1)) < cutoff for i in range(24))


def scan_counts(x):
    flags = low_flags(x)
    counts = Counter(queries=24, positive=sum(flags), review=0, positive_review=0)
    for i, flag in enumerate(flags):
        if flags[i-1] != flag or flags[(i+1) % 24] != flag:
            counts["review"] += 1
            counts["positive_review"] += flag
    return counts


def replay_scans(path):
    total = Counter()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.reader(f), 1):
            if len(row) != 25:
                raise ValueError(f"Row {i}: expected raw 24-channel file with class")
            total.update(scan_counts(tuple(map(float, row[:24]))))
    if not total:
        raise ValueError("No scans")
    return dict(total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scans", help="UCI sensor_readings_24.csv, no header")
    args = parser.parse_args()
    print("Figure 1 / N09:", ticket_candidates("N09", [29, 30]))
    aligned, shifted = rack()
    print("Aligned:", aligned)
    print("Shared shift:", shifted)
    for shift in (0, 1, 2):
        for radius in (0, 1, 2):
            print(f"shift={shift} radius={radius}", sensitivity(shift, radius))
    if args.scans:
        print("Scan replay:", replay_scans(args.scans))
