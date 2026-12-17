# Sensor Coverage Games: Common Interest vs. Equal Share

Code for my CS 4730 (Algorithmic Game Theory) final project by Antoine Cedotal.
It compares how good the worst pure Nash equilibrium is under two payoff rules
for sensor coverage games: Common Interest (CI) and Equal Share (ES).

## Files

| File | What it does |
|---|---|
| `sim.py` | Builds random games, finds every pure Nash equilibrium by checking all k^n profiles, and scores CI and ES |
| `run_experiments.py` | Runs Experiments A, B and C (24 settings, 10,000 games each) and writes `results/per_game.csv` |
| `results/per_game.csv` | Output of `run_experiments.py`: one row per game (240,000 rows) |
| `test.py` | Checks `sim.py` against the class worst cases, a hand-solved game, and a slow reference version |
| `pseudocode.py` | Plain-language outline of the algorithm |

## How to run

Needs Python 3 and NumPy (`pip install -r requirements.txt`).

```
python run_experiments.py   # writes results/per_game.csv
python test.py              # prints PASS/FAIL, ends with ALL TESTS PASSED
```

The base seed is fixed in `run_experiments.py`, so reruns give the same games.

## CSV columns

`experiment, n, m, k, dist, game, q_ci, q_es, qbest_ci, qbest_es, neq_ci, neq_es`

`q_ci` and `q_es` are the quality (worst equilibrium coverage divided by best
coverage) under each rule. `neq_ci` and `neq_es` count the pure equilibria.
