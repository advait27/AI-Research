"""Run every experiment and write results/results.json.

    python3 -m apc.run            # full run (3 processes x 5 seeds x 1,200 cases)
    python3 -m apc.run --quick    # smoke test
"""
from __future__ import annotations
import itertools
import json
import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

from .generate import corpus, CLASSES
from .record import superset, project, nbytes, group_bytes, CONFIGS
from .extract import build_log
from .check import control_flow, evidence

PROCS = ["p2p", "claims", "kyc"]
LABELS = ["OK"] + CLASSES
CORE = ["P", "R", "C", "F", "B", "K"]   # groups a resolver or the extractor reads
QUICK = "--quick" in sys.argv
N = 300 if QUICK else 1200
SEEDS = [0] if QUICK else [0, 1, 2, 3, 4]


def case_flags(world, flags_by_trace, how):
    """Map trace-level flags back to true cases."""
    if how == "session":
        return {c.cid: any(flags_by_trace.get(s, False) for s in c.sessions) for c in world.cases.values()}
    return {c.cid: flags_by_trace.get(c.cid, True) for c in world.cases.values()}


def tally(world, flagged):
    """Counts per class: [n, flagged]."""
    t = {k: [0, 0] for k in LABELS}
    for c in world.cases.values():
        k = c.deviation or "OK"
        t[k][0] += 1
        t[k][1] += int(bool(flagged[c.cid]))
    return t


def versions_of(records):
    return {s["process.case.id"]: s["process.model.version"] for s in records if "process.case.id" in s}


def cf_run(world, R, how, checker, policy, errors="keep", f_aware=False):
    df, assigned = build_log(R, world.p, how, errors=errors, f_declared=f_aware)
    fl = control_flow(df, world.p, checker, policy, versions_of(R) if policy == "case" else None)
    return case_flags(world, fl, how), assigned


def job(args):
    proc, seed, k_fixed, kind = args
    t0 = time.time()
    w = corpus(proc, N, seed, k_fixed=k_fixed)
    rec = superset(w)
    out = {"proc": proc, "seed": seed, "k": k_fixed, "kind": kind,
           "n_cases": len(w.cases), "n_spans": len(rec),
           "n_sessions": len({e.session for e in w.events})}
    by_id = {s["span_id"]: s for s in rec}
    otel = project(rec, ())
    withP = project(rec, ("P",))

    if kind == "sens":
        res = {}
        for name, R, how, pol in (("session", otel, "session", "latest"),
                                  ("heuristic", otel, "heuristic", "any"),
                                  ("object", withP, "object", "case")):
            f, _ = cf_run(w, R, how, "align", pol)
            res[name] = tally(w, f)
        out["cf"] = res
        return out

    # ---- A. control flow alone (OTEL record, or OTEL + P)
    cf = {}
    for checker in ("tbr", "align", "declare"):
        f, _ = cf_run(w, otel, "session", checker, "latest")
        cf[f"session|{checker}|latest|keep"] = tally(w, f)
        for pol in ("latest", "any"):
            for err in ("keep", "drop"):
                f, _ = cf_run(w, otel, "heuristic", checker, pol, err)
                cf[f"heuristic|{checker}|{pol}|{err}"] = tally(w, f)
        for pol in ("latest", "any", "case"):
            for err in ("keep", "drop"):
                f, _ = cf_run(w, withP, "object", checker, pol, err)
                cf[f"object|{checker}|{pol}|{err}"] = tally(w, f)
        RF = project(rec, ("P", "F"))
        f, _ = cf_run(w, RF, "object", checker, "case", "keep", f_aware=True)
        cf[f"object+F|{checker}|case|keep"] = tally(w, f)
    out["cf"] = cf

    # heuristic attribution accuracy (spans the extractor placed in the right case)
    _, ass = build_log(otel, w.p, "heuristic")
    truth = {e.span_id: e.case for e in w.events}
    placed = [(s["span_id"], c) for s, c in ass]
    proc_spans = [e for e in w.events if e.activity is not None or e.tool == w.p.unsanctioned_tool]
    appr = [x for x in placed if by_id[x[0]]["gen_ai.tool.name"] == "approval_gateway"]
    out["heuristic_attr"] = {
        "placed": len(placed), "correct": sum(truth[s] == c for s, c in placed),
        "process_spans": len(proc_spans),
        "approvals_placed": len(appr), "approvals_correct": sum(truth[s] == c for s, c in appr),
        "approvals_total": sum(1 for e in w.events if e.tool == "approval_gateway"),
    }

    # ---- B. factorial over the core groups, both modes, both no-P policies
    cf_cache = {}
    fac = {}
    for r in range(len(CORE) + 1):
        for combo in itertools.combinations(CORE, r):
            G = frozenset(combo)
            R = project(rec, G)
            hasP, hasF = "P" in G, "F" in G
            for nop in ("latest", "any"):
                key = (hasP, hasF, nop if not hasP else "case")
                if key not in cf_cache:
                    cf_cache[key] = cf_run(w, R, "object" if hasP else "heuristic", "align",
                                           "case" if hasP else nop, "keep", f_aware=hasF)
                cflags, cached = cf_cache[key]
                Rby = {s["span_id"]: s for s in R}
                assigned = [(Rby[s["span_id"]], c) for s, c in cached]
                for mode in ("checkable", "any"):
                    ev = evidence(assigned, w.p, G, mode, Rby)
                    comb = {c: cflags[c] or bool(ev.get(c)) for c in cflags}
                    evo = {c: bool(ev.get(c)) for c in cflags}
                    name = "".join(g for g in CORE if g in G) or "-"
                    fac[f"{name}|{mode}|{nop}"] = {"combined": tally(w, comb), "evidence": tally(w, evo)}
    out["factorial"] = fac

    # ---- C. bytes
    out["bytes"] = {
        "superset": nbytes(rec), "ledger": group_bytes(rec), "otel": nbytes(otel),
        "configs": {n: nbytes(project(rec, G)) for n, G in CONFIGS.items()},
    }
    out["secs"] = round(time.time() - t0, 1)
    return out


def main():
    os.makedirs("results", exist_ok=True)
    jobs = [(p, s, 0, "main") for p in PROCS for s in SEEDS]
    if not QUICK:
        jobs += [(p, s, k, "sens") for p in PROCS for s in (0, 1, 2) for k in (1, 2, 4, 8)]
    with Pool(4) as pool:
        res = []
        for r in pool.imap_unordered(job, jobs):
            print(r["proc"], r["seed"], r["kind"], r["k"], r.get("secs"), flush=True)
            res.append(r)
    res.sort(key=lambda r: (r["kind"], r["proc"], r["seed"], r["k"]))
    # OCEL 2.0 export of one corpus per process, validated by reading it back with PM4Py
    import pm4py
    from .extract import to_ocel2
    ocel_stats = {}
    for p in PROCS:
        w = corpus(p, N, 0)
        doc = to_ocel2(project(superset(w), ("P", "O")), w.p)
        path = f"results/ocel/{p}-seed0.jsonocel"
        os.makedirs("results/ocel", exist_ok=True)
        json.dump(doc, open(path, "w"))
        oc = pm4py.read_ocel2_json(path)
        ocel_stats[p] = {"events": len(oc.events), "objects": len(oc.objects),
                         "e2o": len(oc.relations), "o2o": len(oc.o2o),
                         "object_types": sorted(oc.objects["ocel:type"].unique().tolist())}

    json.dump({"n_cases_per_process": N, "seeds": SEEDS, "ocel": ocel_stats, "runs": res},
              open("results/results.json" if not QUICK else "results/quick.json", "w"))


if __name__ == "__main__":
    main()
