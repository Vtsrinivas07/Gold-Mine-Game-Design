"""Propositional logic formalization, CNF encoding, and path verification for Gold Mine."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

Coord = Tuple[int, int]
Literal = int  # Positive = P(r, c), Negative = ~P(r, c)
Clause = Tuple[Literal, ...]


@dataclass(frozen=True)
class LogicVerificationResult:
    """Result of evaluating propositional axioms on a candidate miner path."""

    is_valid: bool
    satisfied_rules: List[str]
    violated_rules: List[str]
    assignments: Dict[str, bool]


def var_id(row: int, col: int, rows: int, cols: int) -> int:
    """Map grid coordinate (row, col) to 1-indexed DIMACS propositional variable P(row, col)."""
    if not (0 <= row < rows and 0 <= col < cols):
        raise ValueError(f"Coordinate ({row}, {col}) out of bounds for {rows}x{cols} mine.")
    return col * rows + row + 1


def var_name(row: int, col: int) -> str:
    """Human-readable propositional symbol P(row, col)."""
    return f"P({row},{col})"


def valid_next_rows(row: int, rows: int) -> List[int]:
    """Return allowed next-column row indices for moves: right-up (/), right (->), right-down (\\)."""
    return [nr for nr in (row - 1, row, row + 1) if 0 <= nr < rows]


def build_gold_mine_cnf(rows: int, cols: int) -> List[Clause]:
    """
    Construct CNF clauses encoding valid Gold Mine paths in propositional logic.

    Variables:
        P(r, c) is True iff the miner occupies cell (r, c) during column step c.

    Axioms encoded:
        1. At-least-one cell visited in each column c:  OR_{r=0..n-1} P(r, c)
        2. At-most-one cell visited in each column c:   (~P(r1, c) OR ~P(r2, c)) for r1 < r2
        3. Transition implication from (r, c) to c+1:
           P(r, c) -> OR_{r' in {r-1, r, r+1} ∩ [0, n)} P(r', c+1)
           which converts to CNF as: (~P(r, c) OR P(r', c+1) ...)
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("Mine dimensions must be positive integers.")

    clauses: List[Clause] = []

    # 1 & 2. Exactly one cell per column (covers start in column 0 and single visit per step)
    for c in range(cols):
        clauses.append(tuple(var_id(r, c, rows, cols) for r in range(rows)))
        for r1 in range(rows):
            for r2 in range(r1 + 1, rows):
                clauses.append((-var_id(r1, c, rows, cols), -var_id(r2, c, rows, cols)))

    # 3. Movement implication clauses: P(r, c) => valid_next_rows(r) in column c + 1
    for c in range(cols - 1):
        for r in range(rows):
            antecedent_neg = -var_id(r, c, rows, cols)
            consequents = tuple(var_id(nr, c + 1, rows, cols) for nr in valid_next_rows(r, rows))
            clauses.append((antecedent_neg, *consequents))

    return clauses


def export_dimacs_cnf(rows: int, cols: int) -> str:
    """Export the propositional Gold Mine transition formula in standard DIMACS CNF format."""
    clauses = build_gold_mine_cnf(rows, cols)
    num_vars = rows * cols
    lines = [
        f"c Gold Mine Propositional Logic Encoding ({rows}x{cols})",
        "c Variable P(r,c) -> col * rows + row + 1",
        f"p cnf {num_vars} {len(clauses)}",
    ]
    for clause in clauses:
        lines.append(" ".join(str(lit) for lit in clause) + " 0")
    return "\n".join(lines)


def path_to_truth_assignment(path: Sequence[Coord], rows: int, cols: int) -> Dict[int, bool]:
    """Build complete propositional truth assignment over P(r, c) from a path."""
    path_set = set(path)
    assignment: Dict[int, bool] = {}
    for c in range(cols):
        for r in range(rows):
            assignment[var_id(r, c, rows, cols)] = (r, c) in path_set
    return assignment


def evaluate_cnf(clauses: Sequence[Clause], assignment: Dict[int, bool]) -> bool:
    """Return True iff every propositional clause evaluates to True under assignment."""
    for clause in clauses:
        satisfied = any(
            (assignment[abs(lit)] if lit > 0 else not assignment[abs(lit)])
            for lit in clause
        )
        if not satisfied:
            return False
    return True


def verify_path_logic(mine: Sequence[Sequence[int]], path: Sequence[Coord]) -> LogicVerificationResult:
    """Verify a candidate miner path against all propositional logic axioms and CNF clauses."""
    rows = len(mine)
    cols = len(mine[0]) if rows > 0 else 0
    satisfied: List[str] = []
    violated: List[str] = []

    if rows == 0 or cols == 0:
        return LogicVerificationResult(False, [], ["Non-empty mine dimension axiom violated"], {})

    # Check bounds first
    out_of_bounds = [pos for pos in path if not (0 <= pos[0] < rows and 0 <= pos[1] < cols)]
    if out_of_bounds:
        violated.append(f"Grid bounds violated at {out_of_bounds}")
        return LogicVerificationResult(False, satisfied, violated, {})

    # Axiom 1: Length & initial column
    if len(path) != cols:
        violated.append(f"Column coverage: expected {cols} visited cells, got {len(path)}")
    else:
        satisfied.append(f"Path covers all {cols} columns (c = 0..{cols - 1})")

    if path and path[0][1] == 0:
        satisfied.append(f"Initial column axiom satisfied: {var_name(path[0][0], 0)} = True")
    else:
        violated.append("Initial column axiom violated: miner must start in column 0")

    # Axiom 2: One cell per column & transition implications
    for idx, (r, c) in enumerate(path):
        if c != idx:
            violated.append(f"Column ordering violated at step {idx}: expected col {idx}, got {c}")
            break
    else:
        satisfied.append("Exactly-one cell per column axiom satisfied")

    transition_ok = True
    for step in range(len(path) - 1):
        r1, c1 = path[step]
        r2, c2 = path[step + 1]
        if c2 != c1 + 1 or r2 not in valid_next_rows(r1, rows):
            violated.append(
                f"Transition implication violated: {var_name(r1, c1)} -> {var_name(r2, c2)} is not (right, right-up, right-down)"
            )
            transition_ok = False
    if transition_ok and len(path) == cols:
        satisfied.append("All transition implications P(r,c) -> (P(r-1,c+1) v P(r,c+1) v P(r+1,c+1)) satisfied")

    # Axiom 3: Direct CNF clause satisfaction check
    assignment = path_to_truth_assignment(path, rows, cols)
    clauses = build_gold_mine_cnf(rows, cols)
    cnf_ok = evaluate_cnf(clauses, assignment)
    if cnf_ok:
        satisfied.append(f"All {len(clauses)} DIMACS CNF propositional clauses satisfied")
    else:
        violated.append("One or more DIMACS CNF propositional clauses evaluated to False")

    named_assign = {
        var_name(r, c): assignment[var_id(r, c, rows, cols)]
        for c in range(cols)
        for r in range(rows)
        if assignment[var_id(r, c, rows, cols)]
    }
    return LogicVerificationResult(
        is_valid=(len(violated) == 0 and cnf_ok),
        satisfied_rules=satisfied,
        violated_rules=violated,
        assignments=named_assign,
    )


def solve_by_propositional_sat(mine: Sequence[Sequence[int]]) -> Tuple[int, List[Coord]]:
    """
    Solve the Gold Mine problem by searching all propositional models (assignments)
    that satisfy build_gold_mine_cnf(rows, cols) and selecting the maximum-gold model.

    Intended for small/medium mines to cross-verify the O(n*m) DP solver against pure logic.
    """
    rows = len(mine)
    cols = len(mine[0])
    clauses = build_gold_mine_cnf(rows, cols)

    best_gold = -1
    best_path: List[Coord] = []

    def backtrack(col: int, current_path: List[Coord], current_gold: int) -> None:
        nonlocal best_gold, best_path
        if col == cols:
            assignment = path_to_truth_assignment(current_path, rows, cols)
            if evaluate_cnf(clauses, assignment) and current_gold > best_gold:
                best_gold = current_gold
                best_path = list(current_path)
            return

        candidate_rows = range(rows) if col == 0 else valid_next_rows(current_path[-1][0], rows)
        for r in candidate_rows:
            current_path.append((r, col))
            backtrack(col + 1, current_path, current_gold + mine[r][col])
            current_path.pop()

    backtrack(0, [], 0)
    return best_gold, best_path
