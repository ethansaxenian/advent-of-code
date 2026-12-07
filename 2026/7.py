from collections import defaultdict, deque

import z3


def part1(input: str) -> str:
    END = "SHOVEL"

    coords = {}
    offset = {}
    between = {}

    for line in input.splitlines():
        match line.split(" "):
            case [id, "is", "at", c]:
                coords[id] = tuple(map(int, c.split(",")))
            case [id, "is", o, "from", f]:
                offset[id] = (tuple(map(int, o.split(","))), f)
            case [id, "is", "between", a, "and", b]:
                between[id] = (a, b)
            case _:
                assert False

    q = deque([END])
    while q:
        u = q.popleft()

        if u in coords:
            continue

        if u in offset:
            (dx, dy), v = offset[u]
            if v in coords:
                (vx, vy) = coords[v]
                coords[u] = vx + dx, vy + dy
                del offset[u]
                continue

            q.append(v)

        if u in between:
            a, b = between[u]
            if a in coords and b in coords:
                (ax, ay), (bx, by) = coords[a], coords[b]
                coords[u] = (ax + bx) // 2, (ay + by) // 2
                del between[u]
                continue

            if a not in coords:
                q.append(a)
            if b not in coords:
                q.append(b)

        q.append(u)

    x, y = coords[END]
    return f"{x},{y}"


def part2(input: str) -> str:
    END = "X"

    known = {}
    offsets = []
    between = []

    for line in input.splitlines():
        match line.split():
            case [name, "is", "at", c]:
                x, y = tuple(map(int, c.split(",")))
                known[name] = (x, y)

            case [name, "is", o, "from", other]:
                dx, dy = map(int, o.split(","))
                offsets.append((name, other, dx, dy))

            case [name, "is", "between", a, "and", b]:
                between.append((name, a, b))

            case _:
                assert False, line

    G = defaultdict[str, set[str]](set)

    for a, b, *_ in offsets:
        G[a].add(b)
        G[b].add(a)

    for a, b, c in between:
        G[a].add(b)
        G[a].add(c)
        G[b].add(a)
        G[c].add(a)

    can_reach_end = set()
    q = deque([END])

    while q:
        u = q.popleft()
        for v in G[u]:
            if v not in can_reach_end:
                can_reach_end.add(v)
                q.append(v)

    # Create coordinates with z3.
    coords = {
        name: (z3.Real(f"x_{name}"), z3.Real(f"y_{name}")) for name in can_reach_end
    }

    solver = z3.Solver()

    # Known coordinates: (nx, ny) = (x, y).
    for name, (x, y) in known.items():
        if name in can_reach_end:
            nx, ny = coords[name]
            solver.add(nx == x, ny == y)

    # Offsets: ax = bx + dx, ay = by + dy.
    for a, b, dx, dy in offsets:
        if a in can_reach_end:
            ax, ay = coords[a]
            bx, by = coords[b]
            solver.add(ax == bx + dx, ay == by + dy)

    # Betweens: (ax, ay) = (bx + cx) / 2, (by + cy) / 2.
    for a, b, c in between:
        if a in can_reach_end:
            ax, ay = coords[a]
            bx, by = coords[b]
            cx, cy = coords[c]
            solver.add(ax == (bx + cx) / 2, ay == (by + cy) / 2)

    assert solver.check() == z3.sat

    # Extract END's coordinates.
    x, y = coords[END]
    model = solver.model()
    result = model.eval(x), model.eval(y)

    return f"{result[0]},{result[1]}"
