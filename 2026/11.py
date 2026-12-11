import operator


def part1(input: str) -> int:
    acc = 2026

    OPS = {
        "+": operator.add,
        "-": operator.sub,
        ">": operator.gt,
        "<": operator.lt,
    }

    def val(v: str) -> int:
        if v == "acc":
            return acc

        return int(v)

    for line in input.splitlines():
        _, _, v1, op, v2, *condition = line.split(" ")
        if condition:
            _, _, inequality, threshold = condition
            assert len(condition) == 4
            if not OPS[inequality](acc, int(threshold)):
                continue

        acc = OPS[op](val(v1), val(v2))

    return acc


def merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    s = sorted(ranges)
    merged = [s[0]]
    for lo, hi in s[1:]:
        p_lo, p_hi = merged[-1]
        if lo > p_hi + 1:
            merged.append((lo, hi))
        else:
            merged[-1] = (p_lo, max(p_hi, hi))

    return merged


def append_if_valid(accs: list[tuple[int, int]], lo: int, hi: int):
    if lo <= hi:
        accs.append((lo, hi))


def part2(input: str) -> int:
    accs = [(2026, 2026)]

    for line in reversed(input.splitlines()):
        _, _, v1, op1, v2, *condition = line.split(" ")
        new_accs = []
        for lo, hi in accs:
            """
            For y = x + b
                => x = y - b
            For y = b - x
                => x = b - y

            For (lo, hi) = (prev_lo, prev_hi) + b
                => prev_lo = lo - b
                => prev_hi = hi - b
            For (lo, hi) = b - (prev_lo, prev_hi)
                => prev_lo = b - hi
                => prev_hi = b - lo
                   (because hi > lo, so b - hi < b - lo)
            """
            if op1 == "+":
                prev_lo = lo - int(v2)
                prev_hi = hi - int(v2)
            elif op1 == "-":
                prev_lo = int(v1) - hi
                prev_hi = int(v1) - lo
            else:
                assert False

            if not condition:
                append_if_valid(new_accs, prev_lo, prev_hi)
                continue

            T = int(condition[3])

            if condition[2] == "<":
                """
                For y = (lo, hi) and x = (prev_lo, prev_hi) and x < T:
                x = (prev_lo, min(prev_hi,  T-1)) is valid if x < T
                and x = (max(lo, T), hi) is valid if x >= T
                """
                # The highest value must be < T.
                append_if_valid(new_accs, prev_lo, min(prev_hi, T - 1))
                # The lowest value must be >= T.
                append_if_valid(new_accs, max(lo, T), hi)

            if condition[2] == ">":
                """
                For y = (lo, hi) and x = (prev_lo, prev_hi) and x > T:
                x = (max(prev_lo, T + 1), prev_hi) is valid if x > T
                and x = (lo, min(hi, T)) is valid if x
                """
                # The lowest value must be > T.
                append_if_valid(new_accs, max(prev_lo, T + 1), prev_hi)
                # The highest value must be <= T.
                append_if_valid(new_accs, lo, min(hi, T))

        accs = merge_ranges(new_accs)

    return sum(hi - lo + 1 for lo, hi in accs)
