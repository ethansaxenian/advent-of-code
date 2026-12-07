from collections import defaultdict, deque

type Grid = dict[str, list[str]]


def parse(input: str) -> Grid:
    grid = defaultdict(list)

    for line in input.splitlines():
        p, rest = line.split("-")
        neighbors = rest.split(",")

        for n in neighbors:
            grid[p].append(n)
            grid[n].append(p)

    return grid


def part1(input: str) -> str:
    G = parse(input)

    middles = []

    for p, neighbors in G.items():
        if len(neighbors) == 4:
            middles.append(p)

    def bfs(start: str) -> int:
        seen = set()
        q = deque([(start, 0)])

        while q:
            p, dist = q.popleft()

            if len(G[p]) == 3:
                return dist

            if p in seen:
                continue

            seen.add(p)

            for n in G[p]:
                q.append((n, dist + 1))

        assert False

    middle = ("", -1)
    for p in middles:
        dist = bfs(p)
        if dist > middle[1]:
            middle = (p, dist)

    return middle[0]


def manhattan_dist(u: tuple[int, int], v: tuple[int, int]) -> int:
    return abs(u[0] - v[0]) + abs(u[1] - v[1])


def part2(input: str) -> str:
    G = parse(input)

    coords = {
        "1": (47, 30),
        "2": (29, 59),
        "3": (56, 35),
    }

    def bfs(start: str) -> dict[str, int]:
        dists = {start: 0}
        q = deque([start])

        while q:
            p = q.popleft()

            for n in G[p]:
                if n not in dists:
                    dists[n] = dists[p] + 1
                    q.append(n)

        return dists

    # Calculate manhattan dist from each of 123 to all points
    dists = {p: bfs(p) for p in coords}

    q = deque(coords.keys())
    while q:
        u = q.popleft()

        # For each neighbor of u
        for v in G[u]:
            if v in coords:
                continue

            # We are trying to find coordinates for each point.
            # Since we know the coordinates of the current point u,
            # we can calculate candidate coordinates for each neighbor
            # v of u. Additionally, a pair of coordinates for a neighbor
            # is only a valid candidate if the manhattan distance to each
            # known coordinate matches the pre-computed bfs distances.
            ux, uy = coords[u]
            candidates = {
                n
                for n in [(ux + 1, uy), (ux, uy + 1), (ux - 1, uy), (ux, uy - 1)]
                if all(manhattan_dist(coords[id], n) == dists[id][v] for id in coords)
            }

            # If there is only a single candidate we can mark it as known
            # and compute distances from this new point via bfs.
            if len(candidates) == 1:
                coord = candidates.pop()
                if v == "2026":
                    return f"{coord[0]},{coord[1]}"

                coords[v] = coord
                dists[v] = bfs(v)
                q.append(v)

    assert False
