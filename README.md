# makefun-mst-blitz
[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/QGYB/makefun-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/QGYB/makefun-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum-spanning-tree solver for large weighted graphs — Kruskal/Prim hybrid, fast bulk parse, exact Python integers.

## Run it

```sh
python3.13 main.py
```

It reads `/input/<id>.in` and writes `/output/<id>.out`. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to use local directories.

## Why this line works

The sparse path bulk-parses integers and sorts edge tuples by weight alone. Kruskal joins distinct components in that order, with inline path halving and union by size. On a generated 87,120-edge graph with weights 1, 2, and 3, it took 111.06 ms versus 166.08 ms for plain Kruskal. On the public practice input it took 115.66 ms versus 125.56 ms.

For at most 512 vertices and at least 32 edges per vertex, Prim keeps only the lightest edge between each pair in an adjacency matrix. The heap queues a vertex only when a cheaper edge reaches it. This path took 95.80 ms on the generated 390-vertex, 77,865-edge dense graph versus 163.81 ms for plain Kruskal. These are medians of five local Python 3.13.18 subprocess runs, including interpreter startup.

## Design note

Each algorithm adds a lightest edge across a cut, so it can extend a minimum spanning tree. Both return `-1` if they run out of usable edges before connecting every vertex. Self-loops cannot cross a cut, and Python integers preserve the exact weights and total.
