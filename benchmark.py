#!/usr/bin/env python3
"""End-to-end timing at the spec maximum: batches totalling ~500k cells."""
import random, subprocess, sys, time

def batch(mazes):
    parts = [str(len(mazes))]
    for rows in mazes:
        parts.append(f"{len(rows)} {len(rows[0])}")
        parts.extend(r.decode() for r in rows)
    return "\n".join(parts) + "\n"

def open_grid(h, w):
    rows = [bytearray(b"." * w) for _ in range(h)]
    rows[0][0] = 83; rows[h-1][w-1] = 71
    return [bytes(r) for r in rows]

def random_grid(rng, h, w, density):
    cells = [35 if rng.random() < density else 46 for _ in range(h*w)]
    cells[0], cells[-1] = 83, 71
    return [bytes(cells[r*w:(r+1)*w]) for r in range(h)]

def snake(h, w):
    grid = [bytearray(b"#" * w) for _ in range(h)]
    for r in range(0, h, 2):
        grid[r] = bytearray(b"." * w)
    for i, r in enumerate(range(1, h, 2)):
        grid[r][w - 1 if i % 2 == 0 else 0] = 46
    grid[0][0] = 83; grid[h-1][0] = 71
    return [bytes(r) for r in grid]

rng = random.Random(7)
cases = {
    "open 5x 300x300 (450k cells)": batch([open_grid(300, 300)] * 5),
    "random30 5x 300x300": batch([random_grid(rng, 300, 300, .3) for _ in range(5)]),
    "random50 5x 300x300": batch([random_grid(rng, 300, 300, .5) for _ in range(5)]),
    "snake 5x 299x300": batch([snake(299, 300)] * 5),
    "small 20x 150x150 (450k)": batch([random_grid(rng, 150, 150, .35) for _ in range(20)]),
}
for name, inp in cases.items():
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        out = subprocess.run([sys.executable, "main.py"], input=inp,
                             capture_output=True, text=True)
        times.append(time.perf_counter() - t0)
    times.sort()
    print(f"{name:32s} answers={out.stdout.split()} min={times[0]:.3f}s median={times[2]:.3f}s")
