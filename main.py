"""Exact 0/1 knapsack solver.

Reads one input file from /input (first line: number of cases; each case is
"n W" followed by n "weight value" pairs) and writes the maximum total value
per case to the matching file in /output.

Method selection (per case, after dropping items that cannot help -- weight
above capacity or non-positive value -- and taking everything when the total
weight already fits):

- Small n (<= 36 items): meet-in-the-middle. Both halves are enumerated,
  the second half is reduced to its Pareto frontier (sorted by weight, best
  value so far), and each left subset is paired with the best fitting right
  subset by binary search.
- Otherwise the cheaper dynamic program wins, comparing the two table sizes
  n * W (DP by weight) and n * total_value (DP by value): DP by weight keeps,
  for every capacity, the best reachable value; DP by value keeps, for every
  total value, the least weight that reaches it and answers the largest value
  whose weight fits.

All arithmetic is exact integer arithmetic, so the chosen method never
changes the answer -- only the running time.
"""
import os
from bisect import bisect_right


def _mitm(items, W):
    h = len(items) // 2

    def subsets(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(w + a, v + b) for a, b in res]
        res.sort()
        out = []
        best = -1
        for w, v in res:
            if v > best:
                out.append((w, v))
                best = v
        return out

    left = subsets(items[:h])
    right = subsets(items[h:])
    rw = [w for w, _ in right]
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + right[i][1]
            if tot > ans:
                ans = tot
    return ans


def _dp_weight(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w == 0:
            for c in range(W + 1):
                dp[c] += v
            continue
        dpl = dp
        for c in range(W, w - 1, -1):
            nv = dpl[c - w] + v
            if nv > dpl[c]:
                dpl[c] = nv
    return dp[W]


def _dp_value(items, V, W):
    INF = W + 1
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        dpl = dp
        for c in range(V, v - 1, -1):
            nw = dpl[c - v] + w
            if nw < dpl[c]:
                dpl[c] = nw
    ans = V
    while dp[ans] > W:
        ans -= 1
    return ans


def solve_case(raw, W):
    items = [(w, v) for w, v in raw if w <= W and v > 0]
    if not items:
        return 0
    tw = 0
    tv = 0
    for w, v in items:
        tw += w
        tv += v
    if tw <= W:
        return tv
    n = len(items)
    if n <= 36:
        return _mitm(items, W)
    if n * W <= n * tv:
        return _dp_weight(items, W)
    return _dp_value(items, tv, W)


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as f:
        data = list(map(int, f.read().split()))
    pos = 0
    t = data[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = data[pos]
        W = data[pos + 1]
        pos += 2
        raw = []
        for _ in range(n):
            raw.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(raw, W)))
    outname = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open('/output/' + outname, 'w') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
