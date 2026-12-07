"""Tests for Gold Mine DP Solver and Propositional Logic Formalization."""
import pytest

from gold_mine import generate_mine, solve_gold_mine
from propositional_logic import (
    build_gold_mine_cnf,
    export_dimacs_cnf,
    solve_by_propositional_sat,
    verify_path_logic,
)


def test_classic_3x3_gold_mine():
    mine = [
        [1, 3, 3],
        [2, 1, 4],
        [1, 6, 4],
    ]
    sol = solve_gold_mine(mine)
    assert sol.max_gold == 12
    assert sol.logic_proof.is_valid is True
    assert sum(mine[r][c] for r, c in sol.path) == 12


def test_4x4_gold_mine_optimum():
    mine = [
        [10, 33, 13, 15],
        [22, 21, 4, 1],
        [5, 1, 2, 3],
        [1, 6, 14, 2],
    ]
    sol = solve_gold_mine(mine)
    assert sol.max_gold == 83
    assert sol.path == [(1, 0), (0, 1), (0, 2), (0, 3)]
    assert sol.moves == ["right-up (/)", "right (->)", "right (->)"]
    assert sol.logic_proof.is_valid is True


def test_edge_dimensions():
    # 1x1 mine
    assert solve_gold_mine([[9]]).max_gold == 9
    # 1xm mine (single row)
    assert solve_gold_mine([[2, 5, 3, 4]]).max_gold == 14
    # nx1 mine (single column)
    sol = solve_gold_mine([[3], [11], [7]])
    assert sol.max_gold == 11
    assert sol.path == [(1, 0)]


def test_invalid_mine_inputs():
    with pytest.raises(ValueError):
        solve_gold_mine([])
    with pytest.raises(ValueError):
        solve_gold_mine([[1, 2], [3]])
    with pytest.raises(ValueError):
        solve_gold_mine([[1, 0], [2, 3]])  # non-positive rejected


def test_dp_matches_propositional_sat_enumeration():
    for seed in range(10):
        mine = generate_mine(rows=4, cols=4, min_gold=1, max_gold=20, seed=seed)
        dp_sol = solve_gold_mine(mine)
        sat_gold, sat_path = solve_by_propositional_sat(mine)
        assert dp_sol.max_gold == sat_gold
        assert verify_path_logic(mine, sat_path).is_valid is True


def test_verify_path_logic_rejects_illegal_moves():
    mine = [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ]
    # Jumping from row 0 directly to row 2 in next column violates transition clause
    illegal_jump = [(0, 0), (2, 1), (2, 2)]
    res = verify_path_logic(mine, illegal_jump)
    assert res.is_valid is False
    assert any("Transition implication violated" in v for v in res.violated_rules)

    # Not starting in column 0
    bad_start = [(0, 1), (0, 2)]
    res2 = verify_path_logic(mine, bad_start)
    assert res2.is_valid is False


def test_dimacs_cnf_export_format():
    cnf = export_dimacs_cnf(3, 3)
    clauses = build_gold_mine_cnf(3, 3)
    lines = cnf.splitlines()
    assert f"p cnf 9 {len(clauses)}" in lines
    assert all(line.endswith(" 0") for line in lines if not line.startswith(("c ", "p ")))
