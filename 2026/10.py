import heapq
import math
from collections import deque

type Cell = tuple[int, int]


def parse(input: str) -> list[tuple[dict[Cell, str], list[Cell], list[Cell]]]:
    grids = []
    for text in input.split("\n\n"):
        G = {}
        robots = []
        shelters = []
        for r, row in enumerate(text.splitlines()):
            for c, char in enumerate(row):
                G[(r, c)] = char
                if char == "@":
                    robots.append((r, c))
                if char == "S":
                    shelters.append((r, c))

        grids.append((G, robots, shelters))

    return grids


def dfs(G: dict[Cell, str], robot: Cell) -> int:
    """
    Find the shortest path to a shelter from a given robot.
    """
    q = deque([(robot, 0)])
    seen = {robot}

    while q:
        (r, c), steps = q.pop()

        for dr, dc in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            n = (r + dr, c + dc)
            if G[n] == "S":
                return steps + 1

            if n not in seen and G[n] == ".":
                seen.add(n)
                q.append((n, steps + 1))

    assert False


def part1(input: str) -> int:
    return math.prod(sum(dfs(G, r) for r in robots) for G, robots, _ in parse(input))


def bfs(G: dict[Cell, str], shelter: Cell) -> tuple[Cell, dict[Cell, int]]:
    """
    Calculate the distance from the shelter to each other cell in the grid.

    Returns the robot's cell and those distances.
    """
    q = deque([(shelter, 0)])

    distances = {shelter: 0}
    robot = None
    while q:
        (r, c), steps = q.popleft()

        for dr, dc in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            n = (r + dr, c + dc)

            if n not in distances and G[n] != "#":
                if G[n] == "@":
                    robot = n
                distances[n] = steps + 1
                q.append((n, steps + 1))

    assert robot is not None
    return robot, distances


def a_star(
    G: dict[Cell, str],
    pairs: list[tuple[Cell, dict[Cell, int]]],
) -> int:
    """
    Find the shortest path to get all robots to a shelter.

    pairs is a list of (robot, distances) tuples, where each robots[i] is in distances[i].
    """
    robots = tuple(b for b, _ in pairs)
    distances = tuple(d for _, d in pairs)

    # Our heuristic is the steps already taken + the shortest path to the shelter.
    heuristic = max(d[b] for b, d in pairs)

    q = [(heuristic, 0, tuple(robots))]
    seen = {robots}

    while q:
        _, steps, bots = heapq.heappop(q)
        if all(G[b] == "S" for b in bots):
            return steps

        for dr, dc in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            # Only advance robots that aren't hitting walls.
            next_bots = tuple(
                [
                    (r, c) if G[(r + dr, c + dc)] == "#" else (r + dr, c + dc)
                    for r, c in bots
                ]
            )

            if next_bots not in seen:
                seen.add(next_bots)
                heuristic = max(d[b] for b, d in zip(next_bots, distances)) + steps + 1
                heapq.heappush(q, (heuristic, steps + 1, next_bots))

    assert False


def part2(input: str) -> int:
    return math.prod(
        a_star(G, [bfs(G, s) for s in shelters]) for G, _, shelters in parse(input)
    )
