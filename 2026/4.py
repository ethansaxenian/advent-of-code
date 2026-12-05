import util


def get_instruction_length(barcode: str) -> int:
    """
    For each possible instruction length n, split the barcode into substrings s_0, s_1, ..., s_k of that length.
    Then, in each substring, if the characters at each index s_0i, s_1i, ..., s_ki are all the same (or '?')
    we have found a valid sequence of instructions. The first value of n we find that satisfies this is thus the correct answer.

    Examples:

    Barcode: roygbv
     n | substrings       | comparisons
    -----------------------------------------------------
     1 | r, o, y, g, b, v | {r,o,y,g,b,v}
     2 | ro, yg, bv       | {r,y,b}, {o,g,v}
     3 | roy, gbv         | {r,g}, {o,b}, {y,v}
     4 | royg, bv         | {r,b}, {o,v}, {y}, {g}
     5 | roygb, v         | {r,v}, {o}, {y}, {g}, {b}
     6 | roygbv           | {r}, {o}, {y}, {g}, {b}, {v}       <--- the smallest n where all comparison sets have one unique element

    Barcode: ??bg?v??
     n | substrings             | comparisons
    -----------------------------------------------------
     1 | ?, ?, b, g, ?, v, ?, ? | {?,?,b,g,?,v,?,?}
     2 | ??, bg, ?v, ??         | {?,b,?,?}, {?,g,v,?}
     3 | ??b, g?v, ??           | {?,g,?}, {?,?,?}, {b,v}
     4 | ??bg, ?v??             | {?,?}, {?,v}, {b,?}, {g,?}    <--- the smallest n where all comparison sets have one unique (non-wildcard) element
     5 | ??bg?, v??             | {?,v}, {?,?}, {b,?}, {g}, {?}
     6 | ??bg?v, ??             | {?,?}, {?,?}, {b}, {g}, {?}, {v}
     7 | ??bg?v?, ?             | {?,?}, {?}, {b}, {g}, {?}, {v}, {?}
     8 | ??bg?v??               | {?}, {?}, {b}, {g}, {?}, {v}, {?}, {?}
    """
    for n in range(1, len(barcode) + 1):
        if all(len({c for c in barcode[i::n] if c != "?"}) <= 1 for i in range(n)):
            return n

    assert False


def part1(input: str) -> int:
    return sum(map(get_instruction_length, input.splitlines()))


def part2(input: str) -> int:
    return get_instruction_length(input.replace("\n", ""))


if __name__ == "__main__":
    util.run(2026, 4, part1, part2)
