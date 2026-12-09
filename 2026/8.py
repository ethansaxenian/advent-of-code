import itertools
import math


def parse(input: str) -> tuple[str, int, int]:
    parts = list(
        itertools.chain.from_iterable(line.split(" ") for line in input.splitlines())
    )
    return parts[1], int(parts[4]), int(parts[7])


def quadratic_formula(*, a: int, b: int, c: int) -> tuple[float, float]:
    return (
        (-b + math.sqrt(b**2 - 4 * a * c)) / (2 * a),
        (-b - math.sqrt(b**2 - 4 * a * c)) / (2 * a),
    )


def num_steps_for_seed_length(base_seed: str, length: int) -> int:
    """
    Return the minimum number of steps needed to generate a seed with len(seed) > length.

    len(seed) + 1 + 2 + 3 + ... + n = len(seed) + ((n^2 + n) // 2)
    length < len(seed) ((n^2 + n) // 2)
    2*(length - len(seed)) < n^2 + n
    length*2 < n^2 + n
    0 < n^2 + n - 2*(length - len(seed))
    """
    return math.ceil(
        max(
            quadratic_formula(
                a=1,
                b=1,
                c=-2 * (length - len(base_seed)),
            )
        )
    )


def gen_seed(base_seed: str, n: int) -> str:
    """
    Generate a seed after performing the algorithm n times.
    """
    seed = base_seed + base_seed[0]
    for i in range(1, n):
        seed += seed[2 * i : i - 1 : -1]

    return seed


def part_for_step(seed: str, n: int) -> str:
    """
    Return the part of the seed that would be appended by the algorithm on the nth step.
    """
    return seed[2 * n - 2 : n - 2 : -1]


def start_index_for_part(base_seed: str, n: int) -> int:
    """
    Return the leftmost index of the part of the seed that would be generated after n steps.
    """
    return len(base_seed) + ((n - 1) * (n - 1 + 1)) // 2


def part1(input: str) -> str:
    seed, password_start, password_length = parse(input)

    steps = num_steps_for_seed_length(seed, password_start + password_length)
    seed = gen_seed(seed, steps)

    assert len(seed) > password_start + password_length

    return seed[password_start - 1 : password_start + password_length - 1]


def part2(input: str) -> str:
    seed, password_start, password_length = parse(input)
    password_start += 100000000000000

    # How many steps do we need to generate a seed long enough to contain the password?
    full_steps = num_steps_for_seed_length(seed, password_start + password_length)

    # How many steps do we need to generate a seed long enough to contain the part which is added by the last step (full_steps)?
    min_steps = num_steps_for_seed_length(seed, 2 * full_steps - 1)

    # Generate this minimum seed.
    min_seed = gen_seed(seed, min_steps)

    # Grab the appended parts of the full seed (starting from the last one)
    # until we know we have our password.
    password_part = ""
    start_index = password_start
    for i in range(full_steps):
        password_part = part_for_step(min_seed, full_steps - i) + password_part
        start_index = start_index_for_part(seed, full_steps - i)
        if start_index < password_start:
            break

    i = password_start - start_index - 1
    j = password_start - start_index - 1 + password_length
    return password_part[i:j]
