import itertools
from collections import Counter

import util

waypoints = "roygbv"
l = len(waypoints)

w = {c: i for i, c in enumerate(waypoints)}


def part1(input: str) -> int:
    d = curr = 0
    for n in (w[x] for x in input.strip()):
        d += ((n - curr) % l) or l
        curr = n

    return d


def part2(input: str) -> int:
    counts = Counter(input.strip())

    d, curr = l * counts["r"], 0
    for n, c in ((w[x], x) for x in reversed(waypoints[1:])):
        d += ((n - curr) % l) + (l * (counts[c] - 1))
        curr = n

    return d


if __name__ == "__main__":
    util.run(2026, 2, part1, part2)
