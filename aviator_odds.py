#!/usr/bin/env python3
"""Build the Aviator game odds tables in data/. Standard library only.

Multiplier of a round, in hundredths (100 means 1.00x):
    h = first 13 hex digits of SHA-512(server_seed + client_seed_1..3)
    m = max(100, floor(97 * N / (N - h))),  N = 2**52
Everything is integer arithmetic, so the rounding down is exact.
"""
import csv
import hashlib
import math
from bisect import bisect_left
from pathlib import Path

N = 2 ** 52
RTP = 97  # percent
SIM_SEED = 20261225
SIM_ROUNDS = 1_000_000
DATA = Path(__file__).resolve().parent / "data"


def multiplier(hex_hash):
    """Multiplier in hundredths from a SHA-512 hex digest."""
    h = int(hex_hash[:13], 16)
    return max(100, RTP * N // (N - h))


def count_reach(k):
    """How many of the 2**52 values of h give a multiplier >= k hundredths.

    For k > 100: floor(97N/(N-h)) >= k  <=>  h >= N - 97N/k,
    which leaves exactly floor(97N/k) values of h.
    """
    return N if k <= 100 else RTP * N // k


def grid():
    """2,000 points in hundredths, from 1.01x to 1000x."""
    bands = [  # first, last, step
        (101, 1000, 1),
        (1005, 3000, 5),
        (3010, 5000, 10),
        (5025, 10000, 25),
        (10100, 20000, 100),
        (20200, 50000, 200),
        (51000, 100000, 1000),
    ]
    return [k for a, b, s in bands for k in range(a, b + 1, s)]


def odds_rows():
    for k in grid():
        reach, above = count_reach(k), count_reach(k + 1)
        yield {
            "multiplier": f"{k / 100:.2f}",
            "count_reach": reach,
            "p_reach": f"{reach / N:.12f}",
            "count_above": above,
            "p_above": f"{above / N:.12f}",
            "one_in": f"{N / reach:.4f}",
            "return_reach": f"{k * reach / (100 * N):.6f}",
            "return_above": f"{k * above / (100 * N):.6f}",
        }


def simulate(rounds=SIM_ROUNDS, seed=SIM_SEED):
    """Sorted multipliers of `rounds` rounds hashed the same way as a game round."""
    out = []
    for i in range(rounds):
        tag = f"{seed}:{i}"
        text = f"server-{tag}a-{tag}b-{tag}c-{tag}"
        out.append(multiplier(hashlib.sha512(text.encode()).hexdigest()))
    out.sort()
    return out


def comparison_rows(results):
    n = len(results)
    for k in grid():
        p = count_reach(k) / N
        hits = n - bisect_left(results, k)
        freq = hits / n
        yield {
            "multiplier": f"{k / 100:.2f}",
            "p_exact": f"{p:.12f}",
            "rounds_reached": hits,
            "p_simulated": f"{freq:.6f}",
            "difference": f"{freq - p:+.6f}",
            "z_score": f"{(freq - p) / math.sqrt(p * (1 - p) / n):+.3f}",
        }


def write_csv(path, rows):
    rows = list(rows)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    DATA.mkdir(exist_ok=True)
    odds = write_csv(DATA / "aviator_odds.csv", odds_rows())
    results = simulate()
    comp = write_csv(DATA / "simulation_comparison.csv", comparison_rows(results))
    by_m = {r["multiplier"]: r for r in odds}
    sim = {r["multiplier"]: r for r in comp}

    print(f"{len(odds)} points, {odds[0]['multiplier']}x to {odds[-1]['multiplier']}x")
    print(f"round ends at 1.00x: {1 - count_reach(101) / N:.4%}")
    print("target   p_reach   p_above      one_in  ret_reach ret_above simulated      z")
    for m in (1.01, 1.5, 2, 3, 5, 10, 20, 50, 100, 500, 1000):
        k = f"{m:.2f}"
        a, s = by_m[k], sim[k]
        print(f"{k:>7} {float(a['p_reach']):9.4%} {float(a['p_above']):9.4%} "
              f"{float(a['one_in']):9.2f} {float(a['return_reach']):10.4f} "
              f"{float(a['return_above']):9.4f} {float(s['p_simulated']):9.4%} {s['z_score']:>6}")
    z = [abs(float(r["z_score"])) for r in comp]
    worst = max(comp, key=lambda r: abs(float(r["z_score"])))
    print(f"simulation: {SIM_ROUNDS:,} rounds, seed {SIM_SEED}")
    print(f"largest |z|: {max(z):.3f} at {worst['multiplier']}x; "
          f"points with |z| > 1.96: {sum(v > 1.96 for v in z)}")
    gap = max(abs(float(r["difference"])) for r in comp)
    print(f"largest absolute difference: {gap * 100:.4f} percentage points")


if __name__ == "__main__":
    main()
