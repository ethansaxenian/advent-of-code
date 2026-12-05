import { execSync } from "node:child_process";
import { parseArgs } from "node:util";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

type Answer = string | number;
type SolverFunction = (input: string) => Answer | Promise<Answer>;

type Solver = {
  part1: SolverFunction;
  part2: SolverFunction;
};

type Arguments = {
  year: number;
  day: number;
  part: 1 | 2;
  test: boolean;
};

const PROJECT_ROOT = path.resolve(__dirname, "..");

function parseArguments(): Arguments {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      part: {
        type: "string",
        short: "p",
        default: "1",
      },
      test: {
        type: "boolean",
        short: "t",
        default: false,
      },
    },
  });

  const [yearText, dayText] = positionals;
  const year = Number(yearText);
  const day = Number(dayText);

  if (!Number.isInteger(year) || !Number.isInteger(day)) {
    throw new Error("Usage: runner <year> <day> [--part 1|2] [--test]");
  }

  if (values.part !== "1" && values.part !== "2") {
    throw new Error("Part must be 1 or 2");
  }

  return {
    year,
    day,
    part: values.part === "1" ? 1 : 2,
    test: values.test ?? false,
  };
}

async function fetchInput(day: number, year: number): Promise<string> {
  const inputDirectory = path.join(PROJECT_ROOT, String(year), "input");
  const inputPath = path.join(inputDirectory, `day${day}.txt`);

  try {
    return (await readFile(inputPath, "utf8")).trim();
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") {
      throw error;
    }
  }

  const email = process.env.AOC_EMAIL;
  const cookie = process.env.AOC_COOKIE;

  if (!email || !cookie) {
    throw new Error("AOC_EMAIL and AOC_COOKIE must be set to fetch input");
  }

  const res = await fetch(`https://adventofcode.com/${year}/day/${day}/input`, {
    headers: new Headers({
      Cookie: `session=${cookie}`,
      "User-Agent": `github.com/ethansaxenian/advent-of-code/tree/main/${year} by ${email}`,
    }),
  });

  if (!res.ok) {
    throw new Error(
      `Could not fetch input: ${res.status} ${res.statusText}`,
    );
  }

  const input = await res.text()
  await mkdir(inputDirectory, { recursive: true });
  await writeFile(inputPath, input);
  return input.trim();
}

async function loadSolver(year: number, day: number): Promise<Solver> {
  const solutionPath = path.join(PROJECT_ROOT, String(year), `${day}.ts`);

  try {
    await readFile(solutionPath);
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") {
      throw new Error(`No solution found at ${solutionPath}`);
    }
    throw error;
  }

  const module = (await import(pathToFileURL(solutionPath).href)) as {
    part1?: unknown;
    part2?: unknown;
  };

  if (typeof module.part1 !== "function") {
    throw new TypeError(`${solutionPath} must export part1(input)`);
  }

  if (typeof module.part2 !== "function") {
    throw new TypeError(`${solutionPath} must export part2(input)`);
  }

  return {
    part1: module.part1 as SolverFunction,
    part2: module.part2 as SolverFunction,
  };
}

async function main(): Promise<void> {
  const args = parseArguments();
  const solver = await loadSolver(args.year, args.day);
  const puzzleInput = args.test
    ? (await readFile("/dev/stdin", "utf8"))
    : await fetchInput(args.day, args.year);

  const solve = args.part === 1 ? solver.part1 : solver.part2;
  const start = process.hrtime.bigint();
  const answer = await solve(puzzleInput.trim());
  const duration = process.hrtime.bigint() - start;

  if (!args.test) {
    execSync("pbcopy", { input: answer.toString() });
  }

  console.log(answer);
  console.log(`Ran in: ${Number(duration) / 1e6}ms`);
}

main()
