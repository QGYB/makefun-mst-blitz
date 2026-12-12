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

The general path bulk-parses edge tuples and sorts by exact integer weight. A single union-find array holds parent indices and negative root sizes. For dense graphs Kruskal first processes a light prefix. If it leaves a single vertex outside the main component, the solver finds that vertex's cheapest attachment by scanning its incident edges. Otherwise it sorts the remaining edges that cross components. A zero-heavy graph starts with the zero edges and converts the remaining weights to integers only for edges that still cross components. With few distinct single-digit weights, it processes one weight bucket at a time.

The star path verifies that each leaf's cheapest spoke is a minimum edge across the cut around that leaf. Parallel edges collapse to their exact minimum by comparing decimal lengths and then digits. Endpoint-only checks can certify a disconnected graph before parsing weights.

Across the eight hidden-case proxies, the sum of median wall times fell from **921.58 ms to 667.26 ms**, a **27.6% reduction**. Across all ten cases, including practice and the maximum sparse stress case, wall time fell from **1,256.25 ms to 998.82 ms**, a **20.5% reduction**. These are medians from 13 interleaved Python 3.13.18 subprocess runs per solver and case. Child CPU time after subtracting a local null interpreter fell by 32.8% across the eight proxies and 23.9% across all ten cases.

The dense and repeated-weight proxies improved by 10.0% and 16.4% in wall time. The endpoint scan paid off on the isolated-vertex proxy, which improved by 55.9%, but added work on practice, which ran 5.5% slower. The chain ran 3.0% slower. All seven public outputs matched byte-for-byte, and 3,585 graph checks agreed with an independent Prim oracle.

## Design note

Kruskal adds the lightest edge joining distinct components and returns `-1` if the graph remains disconnected. Edges within a component can be discarded from later batches, since that component stays connected as the algorithm advances. Self-loops cannot cross a cut, and Python integers preserve the exact weights and total.
