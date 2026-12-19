import os
import sys

sys.setrecursionlimit(10000)


def solve(n, grid, cons):
    full = (1 << n) - 1
    below = [(1 << i) - 1 for i in range(n + 1)]
    domains = [full] * (n * n)
    for i, v in enumerate(grid):
        if v:
            domains[i] = 1 << (v - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + k for k in range(n) if k != c]
            ps += [k * n + c for k in range(n) if k != r]
            peers.append(ps)
    less = [[] for _ in range(n * n)]
    greater = [[] for _ in range(n * n)]
    for a, b in cons:
        less[a].append(b)
        greater[b].append(a)

    def propagate(dom):
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            changed = True
                for b in less[i]:
                    # i < b: i keeps values below max(b), b keeps above min(i)
                    max_b = dom[b].bit_length()
                    allowed = below[max_b - 1]
                    if dom[i] & ~allowed:
                        dom[i] &= allowed
                        changed = True
                        if dom[i] == 0:
                            return None
                    min_i = (dom[i] & -dom[i]).bit_length()
                    allowed_b = full & ~below[min_i]
                    if dom[b] & ~allowed_b:
                        dom[b] &= allowed_b
                        changed = True
                        if dom[b] == 0:
                            return None
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        pick = -1
        pick_bits = n + 1
        for i, d in enumerate(dom):
            bits = d.bit_count()
            if 1 < bits < pick_bits:
                pick = i
                pick_bits = bits
        if pick < 0:
            return dom
        d = dom[pick]
        while d:
            bit = d & -d
            d ^= bit
            trial = dom[:]
            trial[pick] = bit
            got = search(trial)
            if got is not None:
                return got
        return None

    solved = search(domains)
    return [d.bit_length() for d in solved]


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = next(f for f in os.listdir(in_dir) if f.endswith('.in'))
    with open(os.path.join(in_dir, name), 'rb') as fh:
        data = list(map(int, fh.read().split()))
    pos = 0
    lines = []
    if data:
        t = data[0]
        pos = 1
        for _ in range(t):
            n, k = data[pos], data[pos + 1]
            pos += 2
            grid = data[pos:pos + n * n]
            pos += n * n
            cons = []
            for _ in range(k):
                r1, c1, r2, c2 = data[pos:pos + 4]
                pos += 4
                cons.append((r1 * n + c1, r2 * n + c2))
            solved = solve(n, grid, cons)
            for r in range(n):
                lines.append(' '.join(map(str, solved[r * n:(r + 1) * n])))
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as fh:
        fh.write('\n'.join(lines) + ('\n' if lines else ''))


main()
