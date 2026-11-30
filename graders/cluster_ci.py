"""Phase 1.1: honest size. Scores reported with their independent-group count and a cluster-bootstrap interval.

Cells that share a group (a case, client, site or meeting target) are not independent: resample whole groups, not
cells. No model calls.

    from cluster_ci import summarize
    summarize({"cell_id": 1.0, ...}, {"cell_id": "group_id", ...})
    -> {"cells": n, "groups": g, "mean": m, "interval_95": [lo, hi]}
"""
import random


def summarize(scores, groups, draws=4000, seed=20261105):
    by = {}
    for cid, s in scores.items():
        by.setdefault(groups.get(cid, cid), []).append(float(s))
    keys = sorted(by)
    if not keys:
        return {"cells": 0, "groups": 0, "mean": None, "interval_95": None}
    total = sum(len(v) for v in by.values())
    mean = sum(sum(v) for v in by.values()) / total
    rng = random.Random(seed)
    stats = []
    for _ in range(draws):
        pick = [by[keys[rng.randrange(len(keys))]] for _ in keys]
        n = sum(len(v) for v in pick)
        stats.append(sum(sum(v) for v in pick) / n)
    stats.sort()
    return {"cells": total, "groups": len(keys), "mean": round(mean, 4),
            "interval_95": [round(stats[int(draws * 0.025)], 4), round(stats[int(draws * 0.975) - 1], 4)]}


if __name__ == "__main__":
    # self-test: 150 cells in 11 groups vs 150 independent cells, same mean; the grouped interval must be wider
    rng = random.Random(1)
    g = {f"c{i}": f"g{i % 11}" for i in range(150)}
    s = {c: 1.0 if rng.random() < (0.3 if int(g[c][1:]) < 5 else 0.9) else 0.0 for c in g}
    a, b = summarize(s, g), summarize(s, {c: c for c in s})
    print(a, b)
    assert (a["interval_95"][1] - a["interval_95"][0]) > (b["interval_95"][1] - b["interval_95"][0])
