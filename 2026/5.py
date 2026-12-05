from collections import deque
from collections.abc import Callable

import util


def parse(input: str) -> list[Callable[[int], int]]:
    buttons = []
    for button in input.split():
        match list(button[1:-1]):
            case [a]:
                buttons.append(lambda v, a=int(a): v * 10 + a)
            case ["*", a]:
                buttons.append(lambda v, a=int(a): v * a)
            case ["/", a]:
                buttons.append(lambda v, a=int(a): v // a)
            case [a, "-", ">", b]:
                buttons.append(lambda v, a=a, b=b: int(str(v).replace(a, b)))
            case ["o", "c", "t"]:
                buttons.append(lambda v: int(f"{v:o}"))
            case ["b", "k", "s", "p"]:
                buttons.append(lambda v: v // 10)
            case _:
                assert False

    return buttons


def part1(input: str) -> int:
    buttons = parse(input)

    seen = set()
    q = deque([(0, 0)])

    while q:
        v, i = q.popleft()
        if v in seen:
            continue

        seen.add(v)

        if i == 3:
            continue

        for op in buttons:
            q.append((op(v), i + 1))

    return sum(seen)


def part2(input: str) -> int:
    ops = parse(input)

    seen = set()
    q = deque([0])

    while q:
        v = q.popleft()

        for op in ops:
            v_next = op(v)

            if v_next > 9999 or v_next in seen:
                continue

            seen.add(v_next)
            q.append(v_next)

    return sum(seen)


if __name__ == "__main__":
    util.run(2026, 5, part1, part2)
