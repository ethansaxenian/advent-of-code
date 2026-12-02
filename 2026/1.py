import math
from collections import Counter

import util


def part1(input: str) -> int:
    d = Counter(map(int, input.splitlines()))

    nums = [k for k, _ in sorted(d.items(), reverse=True, key=lambda kv: kv[1])[:3]]

    return math.prod(nums)


def part2(input: str) -> int:
    d = Counter(map(int, input.splitlines()))

    nums = [k for k, _ in sorted(d.items(), key=lambda kv: kv[1])[:3]]

    return math.prod(nums)


if __name__ == "__main__":
    util.run(1, 2026, part1, part2)
