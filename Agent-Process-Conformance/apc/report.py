"""Aggregate results.json into the numbers the paper reports (results/summary.json)."""
from __future__ import annotations
import json
import math
import sys
from collections import defaultdict
from itertools import combinations
from .generate import CLASSES

LABELS = ["OK"] + CLASSES
CORE = ["P", "R", "C", "F", "B", "K"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def pool(tallies):
    t = {k: [0, 0] for k in LABELS}
    for x in tallies:
        for k in LABELS:
            t[k][0] += x[k][0]; t[k][1] += x[k][1]
    return t


def rates(t):
    """Recall per deviation class, false-alarm rate on compliant cases, macro score."""
    r = {k: t[k][1] / t[k][0] for k in CLASSES}
    fa = t["OK"][1] / t["OK"][0]
    macro = (sum(r.values()) + (1 - fa)) / (len(CLASSES) + 1)
    return {"recall": {k: round(v, 4) for k, v in r.items()}, "fa": round(fa, 4),
            "fa_ci": wilson(t["OK"][1], t["OK"][0]), "macro": round(macro, 4),
            "silent": {k: round(1 - v, 4) for k, v in r.items()},
            "n": {k: t[k][0] for k in LABELS}}


def shapley(score):
    """Exact Shapley values of the core groups for a set function score(frozenset)."""
    n = len(CORE)
    out = {}
    for g in CORE:
        rest = [x for x in CORE if x != g]
        v = 0.0
        for r in range(n):
            for S in combinations(rest, r):
                w = math.factorial(r) * math.factorial(n - r - 1) / math.factorial(n)
                v += w * (score(frozenset(S) | {g}) - score(frozenset(S)))
        out[g] = round(v, 4)
    return out


def main(path="results/results.json"):
    D = json.load(open(path))
    runs = [r for r in D["runs"] if r["kind"] == "main"]
    S = {"n_cases_per_process": D["n_cases_per_process"], "seeds": D["seeds"]}
    S["corpus"] = {
        "cases": sum(r["n_cases"] for r in runs), "spans": sum(r["n_spans"] for r in runs),
        "sessions": sum(r["n_sessions"] for r in runs),
    }
    # control flow
    keys = runs[0]["cf"].keys()
    S["cf"] = {k: rates(pool([r["cf"][k] for r in runs])) for k in keys}
    S["cf_by_proc"] = {p: {k: rates(pool([r["cf"][k] for r in runs if r["proc"] == p])) for k in keys}
                       for p in sorted({r["proc"] for r in runs})}
    # heuristic attribution
    h = defaultdict(int)
    for r in runs:
        for k, v in r["heuristic_attr"].items():
            h[k] += v
    S["heuristic_attr"] = dict(h)
    # factorial
    fk = runs[0]["factorial"].keys()
    S["factorial"] = {k: {"combined": rates(pool([r["factorial"][k]["combined"] for r in runs])),
                          "evidence": rates(pool([r["factorial"][k]["evidence"] for r in runs]))}
                      for k in fk}
    def name(G):
        return "".join(g for g in CORE if g in G) or "-"
    S["shapley"] = {}
    for mode in ("checkable", "any"):
        for nop in ("latest", "any"):
            S["shapley"][f"{mode}|{nop}"] = shapley(
                lambda G: S["factorial"][f"{name(G)}|{mode}|{nop}"]["combined"]["macro"])
    # minimal sets reaching full detection with no false alarms
    S["minimal"] = {}
    for mode in ("checkable", "any"):
        for nop in ("latest", "any"):
            perfect = [k.split("|")[0] for k, v in S["factorial"].items()
                       if k.endswith(f"|{mode}|{nop}") and v["combined"]["macro"] >= 0.9999]
            perfect = [p for p in perfect if not any(set(q) < set(p) for q in perfect if q != "-")]
            S["minimal"][f"{mode}|{nop}"] = sorted(perfect, key=len)
    # bytes
    tot = defaultdict(float); led = defaultdict(float)
    for r in runs:
        tot["otel"] += r["bytes"]["otel"]; tot["superset"] += r["bytes"]["superset"]
        for n, b in r["bytes"]["configs"].items():
            tot[n] += b
        for g, b in r["bytes"]["ledger"].items():
            led[g] += b
    ncases = S["corpus"]["cases"]
    S["bytes_per_case"] = {k: round(v / ncases, 1) for k, v in tot.items()}
    S["ledger_per_case"] = {g: round(v / ncases, 1) for g, v in led.items()}
    S["overhead_vs_otel"] = {g: round(led[g] / tot["otel"], 4) for g in led}
    # sensitivity to interleaving
    sens = [r for r in D["runs"] if r["kind"] == "sens"]
    if sens:
        S["sens"] = {}
        for k in sorted({r["k"] for r in sens}):
            S["sens"][k] = {m: rates(pool([r["cf"][m] for r in sens if r["k"] == k]))
                            for m in ("session", "heuristic", "object")}
    if "ocel" in D:
        S["ocel"] = D["ocel"]; S["ocel_p2p"] = D["ocel"]["p2p"]
    out = path.replace("results.json", "summary.json").replace("quick.json", "quick-summary.json")
    json.dump(S, open(out, "w"), indent=1)
    return S


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/results.json")
