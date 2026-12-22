#!/usr/bin/env python3
import random, subprocess, sys, unittest
from collections import deque
from main import solve_one

def reference(rows, h, w):
    s = g = None
    for r in range(h):
        for c in range(w):
            if rows[r][c:c+1] == b"S": s = (r, c)
            if rows[r][c:c+1] == b"G": g = (r, c)
    dist = {(s[0], s[1], 0): 0}
    q = deque([(s[0], s[1], 0)])
    while q:
        r, c, used = q.popleft()
        d = dist[(r, c, used)]
        if (r, c) == g: return d
        for nr, nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
            if 0 <= nr < h and 0 <= nc < w:
                nu = used + (rows[nr][nc] == 35)  # '#' == 35
                if nu <= 1 and (nr, nc, nu) not in dist:
                    dist[(nr, nc, nu)] = d + 1
                    q.append((nr, nc, nu))
    return -1

def rand_maze(rng, h, w, density):
    cells = [b"#" if rng.random() < density else b"." for _ in range(h*w)]
    s, g = rng.sample(range(h*w), 2)
    cells[s], cells[g] = b"S", b"G"
    return [b"".join(cells[r*w:(r+1)*w]) for r in range(h)]

class TestMazeDash(unittest.TestCase):
    def test_cases(self):
        cases = [
            ([b"SG", b".."], 1),
            ([b"S#G", b"###", b"..."], 2),          # one wall shortcut
            ([b"S##G", b"####", b"...."], -1),      # needs two walls
            ([b"S..", b".#.", b"..G"], 4),
            ([b"S#", b"#G"], 2),                    # step on wall, then G
            ([b"G#S"], 2),
        ]
        for rows, want in cases:
            self.assertEqual(solve_one(rows, len(rows), len(rows[0])), want, rows)

    def test_random_vs_reference(self):
        rng = random.Random(42)
        for _ in range(800):
            h, w = rng.randint(2, 14), rng.randint(2, 14)
            rows = rand_maze(rng, h, w, rng.choice([0, .2, .35, .5, .65]))
            self.assertEqual(solve_one(rows, h, w), reference(rows, h, w), rows)
        for _ in range(40):
            rows = rand_maze(rng, 40, 40, .3)
            self.assertEqual(solve_one(rows, 40, 40), reference(rows, 40, 40))

    def test_snake_corridor_fallback(self):
        # Long winding corridor: distance >> 128, narrow frontier.
        h = w = 61
        grid = [bytearray(b"#" * w) for _ in range(h)]
        for r in range(0, h, 2):
            grid[r] = bytearray(b"." * w)
        for i, r in enumerate(range(1, h, 2)):
            grid[r][w - 1 if i % 2 == 0 else 0] = 46
        grid[0][0] = 83; grid[h-1][0] = 71
        rows = [bytes(r) for r in grid]
        self.assertEqual(solve_one(rows, h, w), reference(rows, h, w))

    def test_batch_subprocess(self):
        inp = "3\n2 2\nSG\n..\n3 3\nS#G\n###\n...\n3 4\nS##G\n####\n....\n"
        out = subprocess.run([sys.executable, "main.py"], input=inp,
                             capture_output=True, text=True)
        self.assertEqual(out.stdout, "1\n2\n-1\n")

if __name__ == "__main__":
    unittest.main()
