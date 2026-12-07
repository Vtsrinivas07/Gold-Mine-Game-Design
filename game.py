"""Interactive CLI Gold Mine Game & Propositional Logic Solver."""
from __future__ import annotations

import argparse
from typing import List, Optional, Sequence, Tuple

from gold_mine import describe_move, generate_mine, solve_gold_mine, validate_mine
from propositional_logic import (
    Coord,
    export_dimacs_cnf,
    valid_next_rows,
    var_name,
    verify_path_logic,
)

PRESET_MINES = {
    "classic": [
        [1, 3, 3],
        [2, 1, 4],
        [1, 6, 4],
    ],
    "4x4": [
        [10, 33, 13, 15],
        [22, 21, 4, 1],
        [5, 1, 2, 3],
        [1, 6, 14, 2],
    ],
}


def parse_grid_arg(grid_str: str) -> List[List[int]]:
    """Parse semicolon-separated rows of comma-separated ints: '1,3,3;2,1,4;1,6,4'."""
    rows: List[List[int]] = []
    for row_str in grid_str.strip().split(";"):
        if not row_str.strip():
            continue
        rows.append([int(x.strip()) for x in row_str.split(",")])
    validate_mine(rows, require_positive=True)
    return rows


def render_mine(mine: Sequence[Sequence[int]], path: Optional[Sequence[Coord]] = None) -> str:
    """Format the n x m mine grid, highlighting visited coordinates if provided."""
    visited = set(path or [])
    current = path[-1] if path else None
    lines = []
    for r, row in enumerate(mine):
        cells = []
        for c, val in enumerate(row):
            if (r, c) == current:
                cells.append(f"[{val:>2}*]".rjust(6))
            elif (r, c) in visited:
                cells.append(f"[{val:>2}]".rjust(6))
            else:
                cells.append(f" {val:>2} ".rjust(6))
        lines.append(f"r={r} | " + " ".join(cells))
    header = "      " + " ".join(f"c={c}".center(6) for c in range(len(mine[0])))
    return header + "\n" + "\n".join(lines)


def print_solution(mine: Sequence[Sequence[int]]) -> None:
    """Solve mine, print optimal path, gold collected, and propositional logic proof."""
    sol = solve_gold_mine(mine)
    print("\n=== Gold Mine Grid (Optimal Path Highlighted) ===")
    print(render_mine(mine, sol.path))
    print(f"\nMaximum Gold Collected : {sol.max_gold} tons")
    print(f"Optimal Path           : {' -> '.join(f'({r},{c})[{mine[r][c]}]' for r, c in sol.path)}")
    if sol.moves:
        print(f"Moves                  : {' | '.join(sol.moves)}")
    print("\n=== Propositional Logic Verification ===")
    for rule in sol.logic_proof.satisfied_rules:
        print(f"  [TRUE]  {rule}")
    print(f"Active Propositions    : {', '.join(sol.logic_proof.assignments.keys())}")


def play_interactive(mine: List[List[int]]) -> None:
    """Run an interactive terminal Gold Mine session enforced by propositional logic."""
    rows = len(mine)
    cols = len(mine[0])
    print("\n=== Welcome to Gold Mine Game (Propositional Logic Edition) ===")
    print(f"Mine Dimensions: {rows} x {cols}")
    print(render_mine(mine))

    while True:
        try:
            start_r = int(input(f"\nChoose starting row in column 0 (0 to {rows - 1}): ").strip())
            if 0 <= start_r < rows:
                break
        except ValueError:
            pass
        print(f"Invalid row. Enter an integer between 0 and {rows - 1}.")

    path: List[Coord] = [(start_r, 0)]
    total_gold = mine[start_r][0]
    print(f"\nStart at {var_name(start_r, 0)} -> collected {mine[start_r][0]} tons (Total: {total_gold})")

    for c in range(cols - 1):
        curr_r = path[-1][0]
        allowed = valid_next_rows(curr_r, rows)
        options = {}
        for nr in allowed:
            if nr == curr_r - 1:
                options["U"] = nr
            elif nr == curr_r:
                options["R"] = nr
            elif nr == curr_r + 1:
                options["D"] = nr

        print("\n" + render_mine(mine, path))
        prompt_parts = [f"[{k}] {describe_move(curr_r, nr)} -> ({nr},{c+1}) [{mine[nr][c+1]}t]" for k, nr in options.items()]
        print("Valid logical moves (P(r,c) -> P(r',c+1)): " + " | ".join(prompt_parts))

        while True:
            choice = input(f"Select move ({'/'.join(options.keys())}): ").strip().upper()
            if choice in options:
                next_r = options[choice]
                break
            print(f"Rule violation! Propositional clause forbids '{choice}'. Choose one of: {', '.join(options.keys())}")

        path.append((next_r, c + 1))
        total_gold += mine[next_r][c + 1]
        print(f"Moved to {var_name(next_r, c + 1)} (+{mine[next_r][c + 1]}t | Total: {total_gold}t)")

    proof = verify_path_logic(mine, path)
    sol = solve_gold_mine(mine)
    print("\n=== Expedition Complete ===")
    print(render_mine(mine, path))
    print(f"Your Gold Collected    : {total_gold} tons")
    print(f"Optimal Gold Possible  : {sol.max_gold} tons")
    print(f"Logic Proof Valid      : {proof.is_valid}")
    if total_gold < sol.max_gold:
        print(f"Optimal Path Was       : {' -> '.join(f'({r},{c})[{mine[r][c]}]' for r, c in sol.path)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gold Mine Game Design using Propositional Logic.")
    parser.add_argument("--preset", choices=sorted(PRESET_MINES.keys()), default="4x4", help="Built-in mine grid")
    parser.add_argument("--grid", default=None, help="Custom mine grid e.g. '1,3,3;2,1,4;1,6,4'")
    parser.add_argument("--random", nargs=2, type=int, metavar=("ROWS", "COLS"), help="Generate random n x m mine")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for --random")
    parser.add_argument("--solve", action="store_true", help="Run optimal solver non-interactively")
    parser.add_argument("--cnf", action="store_true", help="Print DIMACS CNF propositional clauses")
    args = parser.parse_args()

    if args.grid:
        mine = parse_grid_arg(args.grid)
    elif args.random:
        mine = generate_mine(args.random[0], args.random[1], seed=args.seed)
    else:
        mine = [list(row) for row in PRESET_MINES[args.preset]]

    if args.cnf:
        print(export_dimacs_cnf(len(mine), len(mine[0])))

    if args.solve:
        print_solution(mine)
    else:
        play_interactive(mine)


if __name__ == "__main__":
    main()
