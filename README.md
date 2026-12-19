# Bitset Frontiers in Open Rooms, Cell Steps in Corridors

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/linjiangyu52-coder/maze-solver-p534/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/linjiangyu52-coder/maze-solver-p534/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun competition
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

`main.py` (Python 3.13, standard library only) reads the mazes in
`/input/<id>.in` and writes one shortest-path length per maze to
`/output/<id>.out` (`-1` when E is unreachable). The search runs
from both ends at once, a level at a time, always expanding the
smaller frontier. Large open mazes expand whole frontiers as
Python-integer bit sets — four shifts and a mask per level, with
each row's newline as the zero bit that stops wrap-around — while
dense corridor mazes walk cell by cell over a wall-padded byte
grid, where a bitset level would rescan the whole grid for every
one of tens of thousands of steps. A wall-free maze is answered
directly by its Manhattan distance.

## License

MIT
