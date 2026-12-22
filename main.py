#!/usr/bin/env python3
"""Maze Dash: shortest S->G route, stepping on at most one wall cell.

Input: T, then per maze H W and H rows over S G . #
Output: one integer per maze (minimum steps, or -1).
Grading I/O: reads /input/<id>.in, writes /output/<id>.out
(MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override); stdin/stdout
fallback for local runs.

Algorithm: exact BFS over state (cell, used_wall) with two layers.
Whole-grid bitset BFS (one Python int per layer, padded layout so
shifts never wrap rows) plus a per-cell deque fallback when the
frontier stays narrow for many levels (corridor mazes), where the
bitset step cost per level would dominate.  Standard library only.
"""

import os
import sys

# '#' -> wall; '.', 'S', 'G' -> free.  Two translations of the same rows.
_FREE_BITS = bytes.maketrans(b"#.SG", b"0111")
_WALL_BITS = bytes.maketrans(b"#.SG", b"1000")
_EXPAND = tuple(bytes((byte >> i) & 1 for i in range(8)) for byte in range(256))


def solve_one(rows, h, w):
    joined = b"".join(rows)
    start = joined.find(b"S")
    goal = joined.find(b"G")
    if start < 0 or goal < 0:
        return -1
    sr, sc = divmod(start, w)
    gr, gc = divmod(goal, w)

    # Padded layout width w+2; cell (r,c) at bit (r+1)*width + (w-c).
    # Border bits are 0 in both masks.  Flip vertically when S is in
    # the lower half so the frontier int starts in the low bits.
    width = w + 2
    if sr * 2 >= h:
        lsr, lgr = h - 1 - sr, h - 1 - gr
        ordered = rows
    else:
        lsr, lgr = sr, gr
        ordered = rows[::-1]
    border = b"0" * width
    free = int(border + b"0" + b"00".join(r.translate(_FREE_BITS) for r in ordered)
               + b"0" + border, 2)
    wall = int(border + b"0" + b"00".join(r.translate(_WALL_BITS) for r in ordered)
               + b"0" + border, 2)

    f0 = 1 << ((lsr + 1) * width + (w - sc))   # frontier, wall unused
    f1 = 0                                      # frontier, wall used
    goal_bit = 1 << ((lgr + 1) * width + (w - gc))
    rem0 = free ^ f0          # free cells not visited in layer 0
    rem1 = free | wall        # cells not visited in layer 1
    dist = 0
    next_check = 128
    while f0 or f1:
        if (f0 | f1) & goal_bit:
            return dist
        if dist == next_check:
            next_check += 64
            size = (f0 | f1).bit_count()
            if size <= 32 or (dist >= 384 and size <= 256):
                break
        n0 = ((f0 << 1) | (f0 >> 1) | (f0 << width) | (f0 >> width)) if f0 else 0
        n1 = ((f1 << 1) | (f1 >> 1) | (f1 << width) | (f1 >> width)) if f1 else 0
        new0 = n0 & rem0
        # Layer 1 grows from layer-1 free cells, plus wall cells
        # stepped on from layer 0 (the one allowed wall).
        new1 = (n1 & rem1 & free) | (n0 & rem1 & wall)
        rem0 ^= new0
        rem1 ^= new1
        f0, f1 = new0, new1
        dist += 1
    else:
        return -1

    # Deque fallback: same BFS state, per-cell.  state[i] / state[i+total]
    # = visited in layer 0 / layer 1 (walls pre-marked in layer 0, and
    # border cells marked in both, so no bounds checks are needed).
    total = (h + 2) * width
    all_bits = (1 << total) - 1
    blocked0 = all_bits ^ rem0
    blocked1 = all_bits ^ rem1
    state = bytearray(
        b"".join(_EXPAND[b] for b in blocked0.to_bytes((total + 7) // 8, "little"))[:total]
        + b"".join(_EXPAND[b] for b in blocked1.to_bytes((total + 7) // 8, "little"))[:total]
    )
    wall_b = bytearray(
        b"".join(_EXPAND[b] for b in wall.to_bytes((total + 7) // 8, "little"))[:total]
    )
    goal_idx = (lgr + 1) * width + (w - gc)
    queue = []
    for bits, off in ((f0, 0), (f1, total)):
        while bits:
            low = bits & -bits
            queue.append(low.bit_length() - 1 + off)
            bits ^= low
    head = 0
    append = queue.append
    goal1 = goal_idx + total
    st, wb = state, wall_b
    while head < len(queue):
        level_end = len(queue)
        while head < level_end:
            cell = queue[head]
            head += 1
            if cell == goal_idx or cell == goal1:
                return dist
            if cell < total:  # layer 0: free -> layer 0, wall -> layer 1
                for nb in (cell - 1, cell + 1, cell - width, cell + width):
                    if not st[nb]:
                        st[nb] = 1
                        append(nb)
                    elif wb[nb] and not st[nb + total]:
                        # Blocked in layer 0 + genuine wall: enter once.
                        st[nb + total] = 1
                        append(nb + total)
            else:  # layer 1: free cells only
                base = cell - total
                for nb in (base - 1, base + 1, base - width, base + width):
                    if not st[nb + total] and not wb[nb]:
                        st[nb + total] = 1
                        append(nb + total)
        dist += 1
    return -1


def solve_batch(data):
    if not data:
        return ""
    t = int(data[0])
    idx = 1
    out = []
    for _ in range(t):
        if idx + 1 >= len(data):
            break
        h = int(data[idx]); w = int(data[idx + 1]); idx += 2
        rows = data[idx:idx + h]; idx += h
        out.append(str(solve_one(rows, h, w)) if len(rows) == h else "-1")
    return "\n".join(out) + ("\n" if out else "")


def main():
    # Grading mounts one case at /input/<id>.in and reads
    # /output/<id>.out (grade-local passes the dirs as env vars).
    # Fall back to stdin/stdout for local runs when no case is mounted.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            result = solve_batch(fh.read().split())
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read().split()))


if __name__ == "__main__":
    main()
