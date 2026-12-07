# Gold Mine Game Design (Using Propositional Logic)

An interactive **Gold Mine** game and optimal path solver built with **Propositional Logic (CNF formalization & clause verification)** and **$O(n \times m)$ Dynamic Programming**.

---

## Problem Statement

Given an $n \times m$ gold mine where each cell $(r, c)$ contains a positive integer representing tons of gold:
* The miner starts at **any row** in the **first column** ($c = 0$).
* At each step from $(r, c)$, the miner can move only:
  1. **Right-Up (`/`):** $(r - 1, c + 1)$
  2. **Right (`->`):** $(r, c + 1)$
  3. **Right-Down (`\`):** $(r + 1, c + 1)$
* **Objective:** Maximize the total amount of gold collected while satisfying all movement constraints.

---

## Propositional Logic Formulation (`propositional_logic.py`)

Each cell $(r, c)$ is modeled by a Boolean propositional variable $P(r, c)$ (*"the miner visits cell $(r, c)$"*):

1. **Column Occupancy (At Least One & At Most One per Column $c$):**
   $$\bigvee_{r=0}^{n-1} P(r, c) \quad \text{and} \quad \bigwedge_{0 \le r_1 < r_2 < n} \bigl(\neg P(r_1, c) \lor \neg P(r_2, c)\bigr)$$
2. **Valid Move Transition Implications ($0 \le c < m - 1$):**
   $$P(r, c) \implies \bigvee_{r' \in \{r-1, r, r+1\} \cap [0, n)} P(r', c + 1)$$
   Converted into Conjunctive Normal Form (CNF):
   $$\neg P(r, c) \lor \bigvee_{r' \in \{r-1, r, r+1\} \cap [0, n)} P(r', c + 1)$$

The project also includes:
* **`export_dimacs_cnf(n, m)`** — exports the complete formula in standard `DIMACS CNF` format.
* **`verify_path_logic(mine, path)`** — evaluates every axiom and CNF clause on any candidate path.
* **`solve_by_propositional_sat(mine)`** — searches satisfying truth assignments to cross-verify the $O(n \times m)$ DP optimum.

---

## Project Structure

```text
Gold-Mine-Game-Design/
├── propositional_logic.py   # CNF axioms, DIMACS exporter, path verifier & SAT solver
├── gold_mine.py             # O(n*m) Dynamic Programming solver & random mine generator
├── game.py                  # Interactive playable CLI game & solver entrypoint
├── tests/
│   └── test_gold_mine.py    # Unit, SAT-equivalence, edge-case & CNF tests
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Quick Start

### 1. Play Interactive Game

```bash
python game.py
```

Choose your starting row in column 0 and navigate step-by-step using `U` (`right-up /`), `R` (`right ->`), or `D` (`right-down \`) with real-time propositional move validation.

### 2. Run Optimal Solver + Logic Proof

```bash
# Built-in 4x4 benchmark (max gold = 83 tons)
python game.py --preset 4x4 --solve

# Custom mine grid & DIMACS CNF export
python game.py --grid "1,3,3;2,1,4;1,6,4" --solve --cnf

# Random 5x5 mine
python game.py --random 5 5 --seed 7 --solve
```

### 3. Run Tests

```bash
pip install -r requirements.txt
pytest -v
```

---

## License

Licensed under the [MIT License](LICENSE).
