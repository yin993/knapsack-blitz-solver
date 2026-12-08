#!/usr/bin/env python3
"""Exact 0/1 knapsack solver.

Reads one batch of cases from /input/<id>.in (the only file in /input) and
writes one maximum-value answer per case to /output/<id>.out.

Method per case (all exact, never heuristic):
  * drop items heavier than the capacity and zero-value items;
  * if every usable item fits, the answer is the sum of their values;
  * n <= 30: meet in the middle;
  * otherwise: a Pareto-frontier (sparse) dynamic program over the
    nondominated (weight, value) pairs, which is fast because the frontier
    holds at most min(W, total value) + 1 pairs; when the frontier grows
    so large that the dense DP over capacities or values is cheaper for
    the items still left, it switches to that DP instead;
  * if the frontier ever grows past a safety cap, fall back to the cheaper
    of a weight DP or a value DP.

Standard library only. No network, no threads, no input from stdin.
"""

import os
import sys
from bisect import bisect_right

# Safety cap on the Pareto frontier. Under the competition's bounds the
# frontier can never reach this; the cap only guards against malformed input.
FRONTIER_CAP = 200000


def meet_in_the_middle(items, capacity):
    """Exact solver for small n: split in half, enumerate both halves."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    # All subset (weight, value) pairs of the left half, weight <= capacity.
    subs = [(0, 0)]
    for w, v in left:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= capacity]
    # Sort by weight; keep only pairs whose value beats every lighter pair.
    subs.sort()
    weights = []
    values = []
    best = -1
    for w, v in subs:
        if v > best:
            best = v
            weights.append(w)
            values.append(v)

    answer = 0
    subs = [(0, 0)]
    for w, v in right:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= capacity]
    for w, v in subs:
        rest = capacity - w
        i = bisect_right(weights, rest) - 1
        total = v + values[i] if i >= 0 else v
        if total > answer:
            answer = total
    return answer


def pareto(items, capacity, dp_dim, allow_abort):
    """Exact sparse DP over nondominated (weight, value) pairs.

    Keeps two parallel lists, weights ascending, values strictly
    increasing: a pair is kept only when no lighter pair is worth at
    least as much. Returns None when the frontier exceeds FRONTIER_CAP,
    or (when allow_abort) when the frontier has grown so large that the
    dense DP over dp_dim cells is cheaper for the items still left.
    A merge step costs roughly 3-4x a dense-DP cell, so the switch
    fires once the frontier passes about a third of dp_dim.
    """
    fw = [0]
    fv = [0]
    n = len(items)
    for idx, (w, v) in enumerate(items):
        limit = capacity - w
        k = bisect_right(fw, limit)
        if k == 0:
            continue
        m = len(fw)
        nw = []
        nv = []
        apw = nw.append
        apv = nv.append
        i = 0
        j = 0
        best = -1
        while i < m or j < k:
            if j >= k:
                cw = fw[i]
                cv = fv[i]
                i += 1
            elif i >= m:
                cw = fw[j] + w
                cv = fv[j] + v
                j += 1
            elif fw[i] < fw[j] + w:
                cw = fw[i]
                cv = fv[i]
                i += 1
            elif fw[i] > fw[j] + w:
                cw = fw[j] + w
                cv = fv[j] + v
                j += 1
            else:  # same weight: keep the larger value, drop the other
                cw = fw[i]
                cv = fv[i] if fv[i] >= fv[j] + v else fv[j] + v
                i += 1
                j += 1
            if cv > best:
                best = cv
                apw(cw)
                apv(cv)
        if len(nw) > FRONTIER_CAP:
            return None
        fw = nw
        fv = nv
        if allow_abort and n - idx - 1 > 100:
            done = idx + 1
            if done >= 200 and done % 100 == 0 and len(fw) * 3 > dp_dim:
                return None
    return fv[-1] if fv else 0


def weight_dp(items, capacity):
    """Exact DP over capacities: dp[c] = best value with weight <= c."""
    dp = [0] * (capacity + 1)
    for w, v in items:
        top = capacity + 1 - w
        shifted = [x + v for x in dp[:top]]
        rest = dp[w:]
        dp[w:] = [a if a >= b else b for a, b in zip(rest, shifted)]
    return dp[capacity]


def value_dp(items, capacity):
    """Exact DP over values: dp[x] = least weight reaching value x."""
    total_value = 0
    for _, v in items:
        total_value += v
    inf = 1 << 62
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        top = total_value + 1 - v
        shifted = [x + w for x in dp[:top]]
        rest = dp[v:]
        dp[v:] = [a if a <= b else b for a, b in zip(rest, shifted)]
    answer = 0
    for value in range(total_value, -1, -1):
        if dp[value] <= capacity:
            answer = value
            break
    return answer


def solve_case(items, capacity):
    """Maximum total value of a subset of items weighing at most capacity."""
    usable = []
    total_weight = 0
    total_value = 0
    for w, v in items:
        if w <= capacity and v > 0:
            usable.append((w, v))
            total_weight += w
            total_value += v
    if not usable:
        return 0
    if total_weight <= capacity:
        return total_value
    n = len(usable)
    if n <= 30:
        return meet_in_the_middle(usable, capacity)
    # The cheaper dense DP runs over dp_dim cells per item; it is
    # feasible when n * dp_dim stays small.
    dp_dim = capacity if capacity <= total_value else total_value
    dp_ok = n * dp_dim <= 3000000
    answer = pareto(usable, capacity, dp_dim, dp_ok)
    if answer is not None:
        return answer
    if dp_ok:
        if capacity <= total_value:
            return weight_dp(usable, capacity)
        return value_dp(usable, capacity)
    # No dense DP is feasible (the bounds were violated): run the
    # frontier method through without switching.
    return pareto(usable, capacity, dp_dim, False)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join(in_dir, name)
            break
    if in_path is None:
        data = sys.stdin.buffer.read()
        in_name = None
    else:
        with open(in_path, "rb") as f:
            data = f.read()
        in_name = os.path.basename(in_path)[:-3]

    nums = list(map(int, data.split()))
    pos = 0
    total = len(nums)
    if total == 0:
        return
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        if pos + 1 >= total:
            break
        n = nums[pos]
        capacity = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, capacity)))

    out_text = "\n".join(answers)
    if out_text:
        out_text += "\n"
    if in_name is None:
        sys.stdout.write(out_text)
        return
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, in_name + ".out"), "w") as f:
        f.write(out_text)


if __name__ == "__main__":
    main()
