# Knapsack Blitz Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/yin993/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/yin993/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
`u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`.

`main.py` (Python 3.13, standard library only) reads one batch of cases
from `/input/<id>.in` and writes one maximum-value answer per case to
`/output/<id>.out`.

Method per case — all exact, never heuristic:

- drop items heavier than the capacity and zero-value items;
- if every usable item fits, the answer is the sum of their values;
- n ≤ 30: meet in the middle;
- otherwise: a Pareto-frontier sparse DP over nondominated
  (weight, value) pairs. When the frontier grows so large that the dense
  DP over capacities or values is cheaper for the items still left, it
  switches to that DP instead. A safety cap on the frontier falls back
  to the cheaper dense DP as well.

Verified against the kit's public examples (4/4) and brute force on
hundreds of random small instances.
