import sys
from collections import defaultdict
from collections.abc import Generator
from typing import cast

# sys.setrecursionlimit(20_000)

type Coord = tuple[int, int]
type Grid = dict[Coord, str]


def parse(input: str) -> tuple[Grid, set[Coord]]:
    grid = {}
    damaged = set()

    for r, row in enumerate(input.splitlines()):
        for c, tile in enumerate(row):
            grid[(r, c)] = tile
            if tile == ".":
                damaged.add((r, c))

    return grid, damaged


def neighbors(coord: Coord) -> tuple[Coord, Coord, Coord, Coord]:
    r, c = coord
    return ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))


def connections(grid: Grid, coord: Coord) -> Generator[Coord]:
    t = grid[coord]
    r, c = coord

    d = {
        "|": ((r - 1, c), (r + 1, c)),
        "-": ((r, c - 1), (r, c + 1)),
        "F": ((r + 1, c), (r, c + 1)),
        "7": ((r + 1, c), (r, c - 1)),
        "L": ((r - 1, c), (r, c + 1)),
        "J": ((r - 1, c), (r, c - 1)),
    }

    return (c for c in d[t] if c in grid)


def get_possible(grid: Grid, coord: Coord) -> set[str]:
    up, down, left, right = (grid.get(n, "#") for n in neighbors(coord))
    possible = set("|-F7LJ")

    if up in "#-LJ":
        possible -= set("|LJ")
    if up in "|F7":
        possible -= set("-F7")

    if down in "#-F7":
        possible -= set("|F7")
    if down in "|LJ":
        possible -= set("-LJ")

    if left in "#|7J":
        possible -= set("-7J")
    if left in "-FL":
        possible -= set("|FL")

    if right in "#|FL":
        possible -= set("-FL")
    if right in "-7J":
        possible -= set("|7J")

    return possible


def deduce(grid: Grid, damaged: set[Coord]):
    while True:
        fixed = set()

        for coord in damaged:
            possible = get_possible(grid, coord)
            if len(possible) == 1:
                grid[coord] = possible.pop()
                fixed.add(coord)

        if not fixed:
            break

        damaged -= fixed


def measure(grid: Grid) -> int:
    times = {
        ".": 0,
        "#": 0,
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    return sum(times[tile] * (1 + r + 1000 * c) for (r, c), tile in grid.items())


def print_grid(grid: Grid):
    max_r, max_c = 0, 0
    for r, c in grid:
        max_r = max(max_r, r)
        max_c = max(max_c, c)

    for r in range(max_r + 1):
        for c in range(max_c + 1):
            print(grid[(r, c)], end="")
        print()


def part1(input: str) -> int:
    grid, damaged = parse(input)

    deduce(grid, damaged)

    return measure(grid)


def follow_path(
    G: dict[Coord, set[Coord]],
    start: Coord,
    first_step: Coord,
) -> tuple[Coord, int]:
    previous = start
    current = first_step
    length = 2

    while current != start and len(G[current]) == 2:
        next_coords = G[current] - {previous}
        assert len(next_coords) == 1

        previous, current = current, next_coords.pop()
        length += 1

    return current, length


def tile_from_neighbors(
    coord: Coord,
    linked: set[Coord],
) -> str:
    """
    Return the tile that must be assigned to coord given the linked coordinates.
    """
    r, c = coord

    directions = tuple(sorted((nr - r, nc - c) for nr, nc in linked))
    assert len(directions) == 2

    tiles = {
        ((-1, 0), (1, 0)): "|",
        ((0, -1), (0, 1)): "-",
        ((0, 1), (1, 0)): "F",
        ((0, -1), (1, 0)): "7",
        ((-1, 0), (0, 1)): "L",
        ((-1, 0), (0, -1)): "J",
    }

    return tiles[directions]


def part2(input: str) -> int:
    grid, damaged = parse(input)

    deduce(grid, damaged)

    # Map of coordinate to candidate conenctions
    G: dict[Coord, set[Coord]] = {}
    for c, t in grid.items():
        if t == "#":
            continue

        if t == ".":
            G[c] = {
                neighbor for neighbor in neighbors(c) if grid.get(neighbor, "#") != "#"
            }
        else:
            G[c] = set(connections(grid, c))

    while True:
        changed = False

        for c in iter(G):
            # Already determined.
            if len(G[c]) <= 2:
                continue

            # Neighbors of c that also connect back to c.
            # May include damaged cells.
            mutual_neighbors = {n for n in G[c] if c in G[n]}

            non_damaged_neighbors = {n for n in mutual_neighbors if grid[n] != "."}

            # If we have 2 non-damaged neighbors we know our tile.
            if len(non_damaged_neighbors) == 2:
                G[c] = non_damaged_neighbors
                grid[c] = tile_from_neighbors(c, non_damaged_neighbors)
                changed = True
                continue

            # If we have a single non-damaged neighbor, follow the path.
            if len(non_damaged_neighbors) == 1:
                endpoint, length = follow_path(G, c, non_damaged_neighbors.pop())

                # If we end up next to our starting cell (and we haven't traversed the entire grid)
                # then we know we cannot connect to that cell.
                if length < len(G):
                    mutual_neighbors.discard(endpoint)

            # Update the graph with the narrowed-down set of neighbors.
            if mutual_neighbors != G[c]:
                G[c] = mutual_neighbors
                changed = True

            # Again if we have exactly 2 neighbors we can determine the tile.
            if len(G[c]) == 2:
                grid[c] = tile_from_neighbors(c, G[c])

        if not changed:
            break

    return measure(grid)
