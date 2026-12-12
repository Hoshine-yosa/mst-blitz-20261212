# Minimum Spanning Tree Blitz solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Hoshine-yosa/mst-blitz-20261212/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Hoshine-yosa/mst-blitz-20261212/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Python 3.13 entry (`main.py`, standard library only). Reads the graph from
`/input/<id>.in` and writes the exact MST total weight (or -1 when the
graph is disconnected) to `/output/<id>.out`.

Approach: Kruskal's algorithm with each edge packed into one integer,
`(weight << 32) | (u << 16) | v`, so sorting compares plain ints. The scan
uses an inline union-find with path halving and union by size and stops as
soon as the tree is complete. Totals are exact Python integers.
