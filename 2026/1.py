import math
from collections import Counter


def part1(input: str) -> int:
    d = Counter(input.splitlines())

    nums = [k for k, _ in sorted(d.items(), reverse=True, key=lambda kv: kv[1])[:3]]

    return math.prod(map(int, nums))


def part2(input: str) -> int:
    d = Counter(input.splitlines())

    nums = [k for k, _ in sorted(d.items(), key=lambda kv: kv[1])[:3]]

    return math.prod(map(int, nums))
