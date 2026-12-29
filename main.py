"""Optimal 15-puzzle solver: IDA* with Manhattan + linear conflict.

Reads one 4x4 board (0 = blank) from stdin and prints the minimum
number of single-tile slides to reach the solved state. The heuristic
is admissible, so the first solution IDA* finds is optimal; boards in
this blitz are shallow enough for the search to finish quickly.
"""

import sys

GOAL = tuple(range(1, 16)) + (0,)
# Manhattan distance of tile t at position p.
MD = [[0] * 16 for _ in range(16)]
for t in range(1, 16):
    gr, gc = divmod(t - 1, 4)
    for p in range(16):
        r, c = divmod(p, 4)
        MD[t][p] = abs(r - gr) + abs(c - gc)
MOVES = []
for p in range(16):
    r, c = divmod(p, 4)
    ms = []
    if r > 0:
        ms.append(p - 4)
    if r < 3:
        ms.append(p + 4)
    if c > 0:
        ms.append(p - 1)
    if c < 3:
        ms.append(p + 1)
    MOVES.append(ms)


def heuristic(board):
    """Manhattan distance plus 2 per linear conflict."""
    h = 0
    for p, t in enumerate(board):
        if t:
            h += MD[t][p]
    # Row conflicts: tiles in their goal row, reversed order.
    for r in range(4):
        tiles = [board[r * 4 + c] for c in range(4)]
        tiles = [t for t in tiles if t and (t - 1) // 4 == r]
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if tiles[i] > tiles[j]:
                    h += 2
    # Column conflicts.
    for c in range(4):
        tiles = [board[r * 4 + c] for r in range(4)]
        tiles = [t for t in tiles if t and (t - 1) % 4 == c]
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if tiles[i] > tiles[j]:
                    h += 2
    return h


def solve(board):
    """IDA*: iterative deepening on f = g + h, returns optimal moves."""
    if tuple(board) == GOAL:
        return 0
    board = list(board)
    blank = board.index(0)
    bound = heuristic(board)
    while True:
        stack = [(blank, -1, 0, bound)]
        next_bound = None
        # Iterative DFS to avoid recursion overhead.
        path_blank = [blank]
        iters = [iter(MOVES[blank])]
        g = 0
        prev = [-1]
        found = None
        while iters:
            advanced = False
            for nb in iters[-1]:
                if nb == prev[-1]:
                    continue
                b = path_blank[-1]
                board[b], board[nb] = board[nb], board[b]
                g += 1
                f = g + heuristic(board)
                if f > bound:
                    if next_bound is None or f < next_bound:
                        next_bound = f
                    board[b], board[nb] = board[nb], board[b]
                    g -= 1
                    continue
                if tuple(board) == GOAL:
                    found = g
                    break
                prev.append(b)
                path_blank.append(nb)
                iters.append(iter(MOVES[nb]))
                advanced = True
                break
            if found is not None:
                break
            if not advanced:
                iters.pop()
                prev.pop()
                b = path_blank.pop()
                if path_blank:
                    pb = path_blank[-1]
                    board[b], board[pb] = board[pb], board[b]
                    g -= 1
        if found is not None:
            return found
        bound = next_bound


def main():
    nums = [int(x) for x in sys.stdin.read().replace(",", " ").split()]
    if len(nums) < 16:
        print(0)
        return
    print(solve(tuple(nums[:16])))


if __name__ == "__main__":
    main()
