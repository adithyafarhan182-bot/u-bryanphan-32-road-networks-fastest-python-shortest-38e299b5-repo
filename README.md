# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/adithyafarhan182-bot/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/adithyafarhan182-bot/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5).
Referral: https://make.fun/r/mgwpv082

## Approach

One multi-source search per map: every hub starts at distance 0, so a
map costs a single Dijkstra instead of one per hub. The heap comes from
the C module `_heapq`, skipping the compile cost of the Python `heapq`
module on the read-only sandbox. Input is read as bytes and consumed as
a sequential `map(int, data.split())` stream, so no list of every
integer in the file is ever built.

Adjacency entries pack `(v, w)` into one integer (`v << 20 | w`, since
`w < 2^20`) and heap entries pack `(dist, node)` the same way
(`dist << 13 | node`, since `N <= 5000 < 8192`); the inner loop
allocates no tuples. Stale heap entries are skipped against the
distance array, the reachable count and distance sum accumulate as
nodes settle, and the search stops as soon as every node has settled.

Two special cases are picked per map while the graph is built:

- **Dense small maps** (`M > 2*N^2`): most roads are parallel
  duplicates, so only the cheapest road per ordered pair survives,
  kept in a matrix and then expanded into adjacency lists.
- **Tiny weights** (largest road at most 5): Dial's algorithm with a
  ring of buckets replaces the heap; if every road has length 0 the
  answer is plain reachability with sum 0.

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

Reads the single `<id>.in` file in the input directory and writes
`<id>.out` in the output directory, one `count sum` line per map.
