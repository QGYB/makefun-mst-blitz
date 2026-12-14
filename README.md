# makefun-mst-blitz
[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/QGYB/makefun-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/QGYB/makefun-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning trees for weighted multigraphs using adaptive Kruskal and integer arithmetic.

## Run it

```sh
python3.13 main.py
```

It reads `/input/<id>.in` and writes `/output/<id>.out`. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to use local directories.

## Why this line works

The general path packs each edge into a Python integer. The low 32 bits contain the two 16-bit vertex IDs, and the high bits contain the exact weight. Integer sorting orders the edges by weight, with endpoint order breaking ties. For dense graphs, a sample chooses a decimal-width cutoff. Canonical decimal spelling makes this a complete prefix of the weight order. Kruskal processes that prefix first. A single unattached vertex can join by its cheapest incident edge. When multiple components remain, the solver sorts only the remaining edges that cross components.

A zero-heavy graph builds a reusable selector for the zero edges, contracts their components, and checks only positive edges for crossings. For graphs with a few single-digit weights, each translated selector streams one weight bucket in increasing order. Endpoint tokens are converted as the scan consumes them, and the scan stops as soon as the tree is complete.

On the parallel-edge path, the solver tries to certify that every nonzero vertex has a single lower-numbered predecessor after ignoring loops and grouping copies. Each predecessor chain then reaches zero, so the underlying graph is a tree and the answer is the sum of the minimum-weight copy of each tree edge. A failed certificate falls back to exact Kruskal after deduplication. Decimal length followed by byte order identifies the exact minimum copy.

The star check gathers the cheapest spoke and cheapest non-spoke incident to each leaf in one pass. A star exists only if every leaf has a spoke. Each cheapest spoke must weigh at most the cheapest non-spoke at its leaf, which makes it a minimum edge across that leaf's cut. If either check fails, the solver uses Kruskal. Endpoint-only disconnection checks remain available through the same dispatch.

The eight hidden proxies totaled **616.99 ms**, compared with **661.31 ms** for live polish 1 and **633.91 ms** for polish 2. That is a **6.70%** and **2.67%** reduction, respectively. Across all ten cases, polish 3 totaled **926.00 ms**, compared with **1,008.31 ms** for polish 1 and **947.43 ms** for polish 2, reductions of **8.16%** and **2.26%**. Each total sums per-case medians from 13 interleaved Python 3.13 subprocess runs per solver, including startup. The eight-proxy result falls short of the **10%** shipment threshold.

Against polish 2, the loops and parallel-edge proxy improved from **81.57 ms to 68.42 ms**, repeated weights from **97.47 ms to 93.15 ms**, and zeros and giants from **77.76 ms to 75.80 ms**. The star proxy went from **77.38 ms to 75.79 ms** in the full run and from **76.90 ms to 75.41 ms** in a separate 17-run comparison. Chain remained the largest proxy at **127.87 ms**. All seven public outputs matched byte-for-byte. Another 3,645 graph checks and all ten benchmark cases agreed with an independent Prim oracle.

## Design note

Kruskal adds the lightest edge joining distinct components and returns `-1` if the graph remains disconnected. Edges within a component can be discarded from later batches, since that component stays connected as the algorithm advances. Self-loops cannot cross a cut, and Python integers preserve the exact weights and total.
