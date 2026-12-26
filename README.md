[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/dxiao0438-prog/set-cover-20261225/rank.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/dxiao0438-prog/set-cover-20261225/reward.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover Benchmark (Python)

Entry for [make.fun `Exact Set Cover Benchmark (Python)`](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918):
for each instance in a batch, find the exact minimum number of subsets
that cover the universe, or -1 when some element is in no subset.

## The program

`main.py` (Python 3, standard library only) reads the one input file in
`MAKEFUN_INPUT_DIR` (falling back to `/input`) and writes the answers,
one per line, to the matching `.out` file in `MAKEFUN_OUTPUT_DIR`
(falling back to `/output`).

Subsets are Python integer bitmasks. After dropping empty, duplicate and
dominated subsets, elements are relabelled by degree and conflict size.
A greedy cover gives an upper bound; lower bounds come from the largest
subset sizes, an element packing, and fractional packing weights built
by round-robin increments. Coverability with k subsets is then decided
for k from the lower bound upward by depth-first search branching on
the subsets covering the lowest uncovered element, pruned by the size,
packing and fractional-weight bounds and memoised on uncovered masks.
