#!/usr/bin/env python3
"""64-Maze Blitz: a fast exact shortest-path solver for batches of grid mazes.

For each maze, the fewest 4-directional steps from 'S' to 'E', or -1 when
'E' cannot be reached.

As graded, the program reads the batch from /input/<id>.in (the only file
in /input) and writes one answer per maze to /output/<id>.out. Run locally
with no /input batch, it reads stdin and writes stdout instead (the
listing's sample check: ``python3 main.py < sample.txt``).

Method: bidirectional breadth-first search over a flat grid padded with
walls, layer by layer, always expanding the smaller frontier first. Each
maze is one bytearray with cell states 3 = wall, 0 = unvisited open cell,
1 = reached from 'S', 2 = reached from 'E' (the literals are used in the
hot loop on purpose: they are faster than global lookups). The two searches
meet in the middle, so open mazes and mazes where one end sits in a small
pocket are searched far less than a one-sided BFS would. Pure standard
library, no network, no files besides the batch in and the answers out.
"""

import os
import sys

# byte values in the input grid -> cell states in the search grid:
# '#' -> 3 (wall), '.' -> 0 (unvisited open), 'S' -> 1, 'E' -> 2.
_TABLE = bytes.maketrans(b"#.SE", bytes((3, 0, 1, 2)))


def _bfs(seen, start, end, width):
    """Shortest S-to-E distance by bidirectional BFS, or -1.

    ``seen`` is the padded flat grid (walls 3, open 0, S 1, E 2);
    ``start``/``end`` are the flat indices of 'S'/'E'; ``width`` is the
    padded row width. The frontiers hold one layer each; ``ds``/``de``
    count the layers grown from each end. The first cell where the two
    searches touch gives the shortest path: ``ds + de`` steps.
    """
    from_start = [start]
    from_end = [end]
    ds = 0
    de = 0
    while from_start and from_end:
        if len(from_start) <= len(from_end):
            ds += 1
            nxt = []
            append = nxt.append
            for p in from_start:
                q = p - 1
                v = seen[q]
                if v == 0:
                    seen[q] = 1
                    append(q)
                elif v == 2:
                    return ds + de
                q = p + 1
                v = seen[q]
                if v == 0:
                    seen[q] = 1
                    append(q)
                elif v == 2:
                    return ds + de
                q = p - width
                v = seen[q]
                if v == 0:
                    seen[q] = 1
                    append(q)
                elif v == 2:
                    return ds + de
                q = p + width
                v = seen[q]
                if v == 0:
                    seen[q] = 1
                    append(q)
                elif v == 2:
                    return ds + de
            from_start = nxt
        else:
            de += 1
            nxt = []
            append = nxt.append
            for p in from_end:
                q = p - 1
                v = seen[q]
                if v == 0:
                    seen[q] = 2
                    append(q)
                elif v == 1:
                    return ds + de
                q = p + 1
                v = seen[q]
                if v == 0:
                    seen[q] = 2
                    append(q)
                elif v == 1:
                    return ds + de
                q = p - width
                v = seen[q]
                if v == 0:
                    seen[q] = 2
                    append(q)
                elif v == 1:
                    return ds + de
                q = p + width
                v = seen[q]
                if v == 0:
                    seen[q] = 2
                    append(q)
                elif v == 1:
                    return ds + de
            from_end = nxt
    return -1


def solve_all(data):
    """Solve every maze in a batch; return the answers as bytes."""
    toks = data.split()
    t = int(toks[0])
    i = 1
    res = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        width = c + 2
        grid = bytearray(b"#" * ((r + 2) * width))
        for row in range(r):
            grid[(row + 1) * width + 1:(row + 1) * width + 1 + c] = toks[i]
            i += 1
        seen = grid.translate(_TABLE)
        res.append(str(_bfs(seen, seen.find(1), seen.find(2), width)))
    return ("\n".join(res) + "\n").encode()


def main():
    try:
        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
    except OSError:
        names = []
    if names:
        in_path = os.path.join("/input", names[0])
        with open(in_path, "rb") as f:
            data = f.read()
        out_id = names[0][:-3]
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", out_id + ".out"), "wb") as f:
            f.write(solve_all(data))
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
