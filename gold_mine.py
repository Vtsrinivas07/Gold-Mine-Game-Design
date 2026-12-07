"""Optimal O(n*m) Dynamic Programming solver and mine utilities for Gold Mine Game Design."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from propositional_logic import (
    Coord,
    LogicVerificationResult,
    valid_next_rows,
    verify_path_logic,
)


@dataclass(frozen=True)
class GoldMineSolution:
    """Complete Gold Mine solution with optimal total, cell path, moves, and logic proof."""

    max_gold: int
    path: List[Coord]
    moves: List[str]
    dp_table: List[List[int]]
    logic_proof: LogicVerificationResult


def validate_mine(mine: Sequence[Sequence[int]], require_positive: bool = True) -> None:
    """Validate rectangular n x m gold mine dimensions and field values."""
    if not mine or not mine[0]:
        raise ValueError("Gold mine cannot be empty.")
    cols = len(mine[0])
    for r, row in enumerate(mine):
        if len(row) != cols:
            raise ValueError(f"Row {r} has length {len(row)}, expected {cols}.")
        for c, val in enumerate(row):
            if not isinstance(val, int) or isinstance(val, bool):
                raise ValueError(f"Cell ({r}, {c}) must be an integer, got {type(val).__name__}.")
            if require_positive and val <= 0:
                raise ValueError(f"Cell ({r}, {c}) must contain positive gold tons (> 0), got {val}.")


def describe_move(r1: int, r2: int) -> str:
    """Return directional symbol for transition from row r1 to row r2 in the next column."""
    if r2 == r1 - 1:
        return "right-up (/)"
    if r2 == r1:
        return "right (->)"
    if r2 == r1 + 1:
        return "right-down (\\)"
    raise ValueError(f"Illegal row transition {r1} -> {r2}")


def solve_gold_mine(mine: Sequence[Sequence[int]], require_positive: bool = True) -> GoldMineSolution:
    """
    Find the maximum gold collectable in an n x m mine and reconstruct the optimal path.

    Moves allowed from (r, c):
        - right-up (/):   (r - 1, c + 1)
        - right (->):     (r,     c + 1)
        - right-down (\\): (r + 1, c + 1)
    """
    validate_mine(mine, require_positive=require_positive)
    rows = len(mine)
    cols = len(mine[0])

    dp = [[0] * cols for _ in range(rows)]
    next_row: List[List[Optional[int]]] = [[None] * cols for _ in range(rows)]

    # Base case: rightmost column
    for r in range(rows):
        dp[r][cols - 1] = mine[r][cols - 1]

    # Fill right-to-left using optimal substructure
    for c in range(cols - 2, -1, -1):
        for r in range(rows):
            best_next_val = -1
            best_nr = r
            for nr in valid_next_rows(r, rows):
                if dp[nr][c + 1] > best_next_val:
                    best_next_val = dp[nr][c + 1]
                    best_nr = nr
            dp[r][c] = mine[r][c] + best_next_val
            next_row[r][c] = best_nr

    # Choose optimal starting row in column 0
    start_row = max(range(rows), key=lambda r: dp[r][0])
    max_gold = dp[start_row][0]

    # Reconstruct path and move sequence
    path: List[Coord] = [(start_row, 0)]
    moves: List[str] = []
    curr_r = start_row
    for c in range(cols - 1):
        nr = next_row[curr_r][c]
        assert nr is not None
        moves.append(describe_move(curr_r, nr))
        path.append((nr, c + 1))
        curr_r = nr

    proof = verify_path_logic(mine, path)
    return GoldMineSolution(
        max_gold=max_gold,
        path=path,
        moves=moves,
        dp_table=dp,
        logic_proof=proof,
    )


def generate_mine(
    rows: int,
    cols: int,
    min_gold: int = 1,
    max_gold: int = 25,
    seed: Optional[int] = None,
) -> List[List[int]]:
    """Generate a random n x m mine with positive integer gold amounts."""
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be positive.")
    if min_gold <= 0 or max_gold < min_gold:
        raise ValueError("Gold range must satisfy 0 < min_gold <= max_gold.")
    rng = random.Random(seed)
    return [[rng.randint(min_gold, max_gold) for _ in range(cols)] for _ in range(rows)]
