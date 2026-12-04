import util


def part1(input: str) -> int:
    grid = input.splitlines()
    rows = len(grid)
    cols = len(grid[0])

    n = 0

    for r, row in enumerate(grid):
        for c, char in enumerate(row):
            if char == "#":
                n += sum(
                    1
                    for i in range(1, min(rows - r, cols - c))
                    if (
                        # along the column
                        grid[r + i][c] == "#"
                        # along the row
                        and row[c + i] == "#"
                        # diagonal
                        and grid[r + i][c + i] == "#"
                    )
                )

    return n


def part2(input: str) -> int:
    grid = input.splitlines()
    rows = len(grid)
    cols = len(grid[0])

    n = 0

    for r, row in enumerate(grid):
        for c, char in enumerate(row):
            if char == "#":
                # Look through rows here and below.
                # r + dr < rows; dr < rows - r
                # c - dr >= 0; c >= dr; dr < c + 1
                for dr in range(min(rows - r, c + 1)):
                    # Look through columns to the right.
                    # r + dr + dc < rows; dc < rows - r - dr
                    # c + dc < cols; dc < cols - c
                    for dc in range(1, min(rows - r - dr, cols - c)):
                        if (
                            # Top right corner.
                            grid[r + dr][c + dc] == "#"
                            # Bottom left corner.
                            and grid[r + dc][c - dr] == "#"
                            # Bottom right corner.
                            and grid[r + dr + dc][c + dc - dr] == "#"
                        ):
                            n += 1

    return n


if __name__ == "__main__":
    util.run(2026, 3, part1, part2)
