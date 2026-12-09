import argparse
import importlib.util
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Literal, Protocol, cast

PROJECT_ROOT = Path(__file__).parent.parent


class Solver(Protocol):
    def part1(self, data: str) -> int | str: ...
    def part2(self, data: str) -> int | str: ...


class Args(argparse.Namespace):
    day: int
    year: int
    part: Literal[1, 2]
    test: bool


def parse_cli() -> Args:
    parser = argparse.ArgumentParser()

    parser.add_argument("year", type=int)
    parser.add_argument("day", type=int)
    parser.add_argument(
        "-p",
        "--part",
        type=int,
        help="which part to run",
        default=1,
        choices=[1, 2],
    )
    parser.add_argument(
        "-t",
        "--test",
        help="use test input",
        action=argparse.BooleanOptionalAction,
    )

    return cast(Args, parser.parse_args())


def fetch_input(*, year: int, day: int) -> str:
    input_dir = Path(PROJECT_ROOT / str(year) / "input")
    input_dir.mkdir(exist_ok=True)

    input_path = Path(input_dir / f"day{day}.txt")
    if input_path.exists():
        return input_path.read_text().strip()

    AOC_EMAIL = os.environ["AOC_EMAIL"]
    AOC_COOKIE = os.environ["AOC_COOKIE"]

    req = urllib.request.Request(
        f"https://adventofcode.com/{year}/day/{day}/input",
    )
    req.add_header("Cookie", f"session={AOC_COOKIE}")
    req.add_header(
        "User-Agent",
        f"github.com/ethansaxenian/advent-of-code/tree/main/{year} by {AOC_EMAIL}",
    )

    with urllib.request.urlopen(req) as response:
        puzzle_input = response.read().decode("utf-8").strip()

    input_path.write_text(puzzle_input)

    return puzzle_input.strip()


def load_solver(*, year: int, day: int) -> Solver:
    solution_path = PROJECT_ROOT / str(year) / f"{day}.py"

    if not solution_path.exists():
        raise FileNotFoundError(f"No solution found at {solution_path}")

    spec = importlib.util.spec_from_file_location(f"aoc_{year}_{day}", solution_path)

    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {solution_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    if not callable(getattr(module, "part1", None)):
        raise TypeError("Solution must define part1(data)")
    if not callable(getattr(module, "part2", None)):
        raise TypeError("Solution must define part2(data)")

    return cast(Solver, module)


if __name__ == "__main__":
    args = parse_cli()

    solution = load_solver(year=args.year, day=args.day)

    func = solution.part1 if args.part == 1 else solution.part2

    if args.test:
        input = sys.stdin.read()
    else:
        input = fetch_input(year=args.year, day=args.day)

    start = time.perf_counter_ns()
    answer = func(input)
    duration = time.perf_counter_ns() - start

    if not args.test:
        subprocess.run("pbcopy", input=str(answer).encode(), check=True)

    print(answer)

    print(f"Ran in: {duration / 1e6}ms")
