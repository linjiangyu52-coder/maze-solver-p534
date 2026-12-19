"""Maze shortest-path solver: bitset frontiers in open rooms, cells in corridors.

Reads the single file in /input and writes one answer per maze to the
matching file in /output; mazes are separated by one empty line.

Two engines share the same bidirectional, level-at-a-time search from
S and E, always expanding the smaller frontier:

* Open, large mazes (few walls, both sides wide) expand whole
  frontiers at once as Python integers used as bit sets.  One level
  is four shifts and a mask, all in C, so a wide-open grid costs a
  few big-int operations per step of the path instead of one Python
  loop iteration per cell.  The newline ending each row becomes a
  zero bit, which is exactly the wall that stops a shift from
  wrapping into the next row.
* Corridor mazes (dense walls, or a thin grid) walk cell by cell
  over a wall-padded byte grid, marking visited cells in place.
  Their paths can be tens of thousands of moves long, where a
  bitset level would rescan the whole grid for every step.

A maze with no walls at all is answered by the Manhattan distance.
"""

import os

# Byte -> '0' for walls and row-ending newlines, '1' for open cells,
# so int(translated, 2) is the open-cell bit set of the whole maze.
_BITS = bytes(48 if b in (10, 35) else 49 for b in range(256))


def _bitset_solve(maze, stride, start, goal):
    """Bidirectional BFS with frontiers as Python-int bit sets."""
    open_mask = int(maze.translate(_BITS), 2)
    top = len(maze) - 1
    front_a = 1 << (top - start)
    front_b = 1 << (top - goal)
    seen_a = front_a
    seen_b = front_b
    avail_a = open_mask ^ front_a
    avail_b = open_mask ^ front_b
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        if front_a.bit_count() <= front_b.bit_count():
            dist_a += 1
            front_a = (
                (front_a << 1) | (front_a >> 1)
                | (front_a << stride) | (front_a >> stride)
            ) & avail_a
            if front_a & seen_b:
                return dist_a + dist_b
            seen_a |= front_a
            avail_a &= ~front_a
        else:
            dist_b += 1
            front_b = (
                (front_b << 1) | (front_b >> 1)
                | (front_b << stride) | (front_b >> stride)
            ) & avail_b
            if front_b & seen_a:
                return dist_a + dist_b
            seen_b |= front_b
            avail_b &= ~front_b
    return -1


def _cell_solve(maze, stride, start, goal):
    """Bidirectional BFS cell by cell over a wall-padded byte grid."""
    # A wall row above and below, plus each row's newline byte (10),
    # means no neighbour index ever wraps or leaves the grid.  Open
    # bytes ('.', 'S', 'E') are all > 35; walls, newlines and the
    # visited markers 1 and 2 are not.
    grid = bytearray(b"#" * stride + maze + b"\n" + b"#" * stride)
    start += stride
    goal += stride
    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for cell in front_a:
                nb = cell - 1
                v = grid[nb]
                if v == 2:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 1
                    append(nb)
                nb = cell + 1
                v = grid[nb]
                if v == 2:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 1
                    append(nb)
                nb = cell - stride
                v = grid[nb]
                if v == 2:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 1
                    append(nb)
                nb = cell + stride
                v = grid[nb]
                if v == 2:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 1
                    append(nb)
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                nb = cell - 1
                v = grid[nb]
                if v == 1:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 2
                    append(nb)
                nb = cell + 1
                v = grid[nb]
                if v == 1:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 2
                    append(nb)
                nb = cell - stride
                v = grid[nb]
                if v == 1:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 2
                    append(nb)
                nb = cell + stride
                v = grid[nb]
                if v == 1:
                    return dist_a + dist_b
                if v > 35:
                    grid[nb] = 2
                    append(nb)
            front_b = nxt
    return -1


def solve(maze):
    """Return the fewest moves from S to E in one maze, or -1."""
    maze = maze.rstrip(b"\n")
    width = maze.find(b"\n")
    if width < 0:
        width = len(maze)
    stride = width + 1
    start = maze.find(83)  # 'S'
    goal = maze.find(69)  # 'E'
    walls = maze.count(35)  # '#'
    if walls == 0:
        return abs(start // stride - goal // stride) + abs(
            start % stride - goal % stride
        )
    rows = (len(maze) + 1) // stride
    cells = rows * width
    if cells >= 12000 and width >= 8 and rows >= 8 and walls * 10 < cells * 3:
        return _bitset_solve(maze, stride, start, goal)
    return _cell_solve(maze, stride, start, goal)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(maze)) for maze in data.rstrip(b"\n").split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
