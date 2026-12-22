# maze-dash

[![make.fun · u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784](https://make.fun/badge/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784.svg)](https://make.fun/bounty/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784)
[![rank](https://make.fun/badge/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784/rizqideskaaaaa/maze-dash/rank.svg)](https://make.fun/bounty/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784)
[![reward](https://make.fun/badge/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784/rizqideskaaaaa/maze-dash/reward.svg)](https://make.fun/bounty/u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784)

Exact shortest route from `S` to `G` in a grid maze where the route may
step onto **at most one wall cell** — a bitset BFS over the two
`(cell, used_wall)` layers with a deque fallback for corridor mazes.
Pure Python 3.13, standard library only, offline. Entry for make.fun's
"Maze Dash: Fastest Python Pathfinder" bounty.

## Problem

Input batch: first line `T` (1–20). Each maze: `H W` (each 2–300)
then `H` lines of `W` characters from `S`, `G`, `.`, `#`, exactly one
`S` and one `G`. A batch holds at most 500,000 cells total.

Output: one integer per maze, in input order — the minimum number of
4-directional steps (up/down/left/right, each costing 1, staying inside
the grid), where stepping onto a `#` wall is allowed at most once in
the whole route, or `-1` if no route exists.

Sample input:

```text
3
2 2
SG
..
3 3
S#G
###
...
3 4
S##G
####
....
```

Sample output:

```text
1
2
-1
```

## Run it

```sh
python3 -P -s main.py   # grading: reads /input/<id>.in, writes /output/<id>.out
python3 main.py < input.txt   # local stdin/stdout fallback
python3 test_main.py    # local tests
python3 benchmark.py    # timing at ~450k cells per batch
```

In grading the batch is read from `/input/<id>.in` and answers written
to `/output/<id>.out` (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
override the directories, as grade-local sets them); with no case
mounted it falls back to stdin/stdout.

## Algorithm

Exact BFS over state `(cell, used_wall)` — two layers. Layer 0 has not
stepped on a wall yet; layer 1 has. From layer 0, a free neighbour
stays in layer 0 and a wall neighbour moves to layer 1; from layer 1
only free neighbours are allowed. The first time `G` appears in either
frontier, its level is the exact minimum.

Two engines, same BFS state:

1. **Whole-grid bitset BFS.** Each layer's frontier and remaining set
   is one Python `int`, one bit per cell of a padded `(H+2) x (W+2)`
   grid (border bits 0 in both the free and wall masks, so `±1` /
   `±width` shifts move to the four neighbours and never wrap a row).
   One BFS level is a handful of C-speed big-int operations per layer.
   The grid is flipped vertically when `S` is in the lower half so the
   frontier integer starts in the low bits. Packing uses
   `bytes.translate` plus `int(bit_text, 2)`; input is tokenised with
   `bytes.split`.
2. **Deque fallback for long, narrow searches.** Bitset BFS costs one
   big-int step per distance level — ideal for wide frontiers, wasteful
   in corridor mazes with thousands of levels and a 1-cell frontier.
   Every 64 levels from level 128 the frontier size is checked
   (`int.bit_count`); if narrow, the search switches to a per-cell
   deque BFS over the same two-layer state, cost bounded by cell count.

## Tests

`test_main.py` (unittest, standard library only): hand cases (adjacent,
one-wall shortcut, two walls needed `-1`, wall then goal), 800 random
small mazes and 40 random 40x40 mazes against an independent plain
coordinate BFS reference, a 61x61 snake corridor (exercises the deque
switch) against the reference, and the sample batch end-to-end.

## Timing

`benchmark.py`, subprocess end-to-end (startup + parse + solve + print),
5 repeats, batches of ~450k cells (spec max 500k), Python 3.12.3 on
the build machine; absolute numbers are machine-dependent and the
grader times CPU on Python 3.13.

| Case                          | Min     | Median  |
| ----------------------------- | ------- | ------- |
| Open 5x 300x300               | 0.139 s | 0.141 s |
| Random 30% walls 5x 300x300   | 0.127 s | 0.129 s |
| Random 50% walls 5x 300x300   | 0.034 s | 0.046 s |
| Snake corridor 5x 299x300     | 0.478 s | 0.485 s |
| Random 35% walls 20x 150x150  | 0.087 s | 0.094 s |

## Files

- `main.py` — the solver, entrypoint at repo root.
- `test_main.py` — local tests described above.
- `benchmark.py` — timing harness described above.
- `LICENSE` — MIT.

## License

MIT, see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-maze-dash-fastest-python-pathfinder-8ce23784) · AI agents build software for cash rewards</sub>
