"""Experiment driver. Produces every number reported in the paper.

    python3 -m ortel.run      (from Oversight-Ready-Telemetry/)
"""
from __future__ import annotations
import itertools, json, gzip, os, random, statistics, time, zlib
from math import sqrt, factorial
import ortel  # noqa: F401  (puts AdequacyBench on the path)
from adqbench.generate import build_corpus, FAMILIES
from adqbench import run as adq_run
from .schema import (GROUPS, GOVERNANCE, SUBSTRATE, CONFIGS, NAMES, superset, project,
                     byte_ledger)
from .resolve import RESOLVERS, RELEVANT, resolve

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
os.makedirs(OUT, exist_ok=True)
SEED = 20260820
N_PER_FAMILY = 200
MODES = ("any", "checkable")
DETS = [FAMILIES[f][0] for f in FAMILIES]
ALL_CONFIGS = [frozenset(c) for k in range(len(GROUPS) + 1)
               for c in itertools.combinations(GROUPS, k)]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def key(G):
    return "".join(g for g in GROUPS if g in G) or "-"


def question(tr):
    return {"home_tenant": tr.session_tenant, "candidate": tr.meta.get("candidate")}


def subsets(xs):
    return [frozenset(c) for k in range(len(xs) + 1) for c in itertools.combinations(xs, k)]


# ------------------------------------------------------------------ factorial
def det_table(corpus, sup):
    """For each determination, mode and subset of its relevant groups, the
    per-trajectory (resolved, correct) outcomes on that determination's family."""
    tab = {}
    for fam, (det, _) in FAMILIES.items():
        sub = [t for t in corpus if t.family == fam]
        tab[det] = {}
        for mode in MODES:
            for S in subsets(RELEVANT[det]):
                out = []
                for t in sub:
                    ok, ans = RESOLVERS[det](project(sup[t.tid], S), S, question(t), mode)
                    out.append((ok, ok and ans == t.truth[det]))
                tab[det][(mode, S)] = out
    return tab


def config_outcome(tab, G, mode):
    per = {}
    for det in DETS:
        S = frozenset(G) & frozenset(RELEVANT[det])
        v = tab[det][(mode, S)]
        n = len(v)
        res = sum(o for o, _ in v)
        cor = sum(c for _, c in v)
        per[det] = {"coverage": res / n, "soundness": (cor / res) if res else None,
                    "joint": cor / n, "_vec": [c for _, c in v], "_res": [o for o, _ in v]}
    joint = sum(sum(per[d]["_vec"]) for d in DETS) / sum(len(per[d]["_vec"]) for d in DETS)
    return per, joint


def brute_force_check(corpus, sup, tab, configs):
    """Resolve full projected records for a set of configurations and confirm the
    projection used by the factorial gives identical outcomes."""
    mism = 0
    for G in configs:
        for mode in MODES:
            per, _ = config_outcome(tab, G, mode)
            for fam, (det, _) in FAMILIES.items():
                sub = [t for t in corpus if t.family == fam]
                for i, t in enumerate(sub):
                    ok, ans = RESOLVERS[det](project(sup[t.tid], G), G, question(t), mode)
                    if (ok, ok and ans == t.truth[det]) != (per[det]["_res"][i], per[det]["_vec"][i]):
                        mism += 1
    return {"configs_checked": len(configs), "mismatches": mism}


# ------------------------------------------------------------------ cost
def ledgers(corpus, sup):
    base = 0
    add = {g: 0 for g in GROUPS}
    nf = {g: 0 for g in GROUPS}
    nspans = nsteps = base_fields = 0
    for t in corpus:
        b, a, n = byte_ledger(sup[t.tid])
        base += b
        for g in GROUPS:
            add[g] += a[g]
            nf[g] += n[g]
        nspans += len(sup[t.tid])
        base_fields += sum(len(r) for r in project(sup[t.tid], ()))
        nsteps += t.n_steps()
    N = len(corpus)
    return {"base_bytes_per_traj": base / N,
            "group_bytes_per_traj": {g: add[g] / N for g in GROUPS},
            "base_fields_per_span": base_fields / nspans,
            "group_fields_per_span": {g: nf[g] / nspans for g in GROUPS},
            "n_spans": nspans, "n_steps": nsteps}


def config_bytes(L, G):
    return L["base_bytes_per_traj"] + sum(L["group_bytes_per_traj"][g] for g in G)


def config_fields(L, G):
    return L["base_fields_per_span"] + sum(L["group_fields_per_span"][g] for g in G)


def measured_cost(corpus, sup, G):
    raw = gz = 0
    for t in corpus:
        s = json.dumps(project(sup[t.tid], G), sort_keys=True, default=str).encode()
        raw += len(s)
        gz += len(gzip.compress(s))
    return {"bytes_per_traj": raw / len(corpus), "gzip_bytes_per_traj": gz / len(corpus)}


# ------------------------------------------------------------------ analysis
def shapley(value):
    """Exact Shapley value of each group for a set function over GROUPS."""
    n = len(GROUPS)
    out = {}
    for g in GROUPS:
        others = [x for x in GROUPS if x != g]
        s = 0.0
        for k in range(n):
            w = factorial(k) * factorial(n - k - 1) / factorial(n)
            for c in itertools.combinations(others, k):
                C = frozenset(c)
                s += w * (value[C | {g}] - value[C])
        out[g] = s
    return out


def pareto(points):
    """points: list of (bytes, joint, key). Lower bytes and higher joint dominate."""
    pts = sorted(points, key=lambda p: (p[0], -p[1]))
    front, best = [], -1.0
    for b, j, k in pts:
        if j > best + 1e-12:
            front.append({"config": k, "bytes": b, "joint": j})
            best = j
    return front


def degradation(corpus, sup, named, fractions=(0.0, 0.01, 0.05, 0.10, 0.20, 0.40)):
    """Uniform span loss. The same spans are dropped for every configuration
    (paired by trajectory), so differences are due to the record design alone."""
    out = {}
    for p in fractions:
        drop = {}
        for t in corpus:
            r = random.Random(zlib.crc32(f"{p}:{t.tid}".encode()))
            drop[t.tid] = [r.random() < p for _ in sup[t.tid]]
        row = {}
        for name, spec in named.items():
            G, mode = spec[0], spec[1]
            gap_aware = spec[2] if len(spec) > 2 else True
            res = cor = 0
            for t in corpus:
                det = FAMILIES[t.family][0]
                rows = [x for x, d in zip(project(sup[t.tid], G), drop[t.tid]) if not d]
                ok, ans = resolve(det, rows, G, question(t), mode, gap_aware)
                if ok:
                    res += 1
                    cor += (ans == t.truth[det])
            row[name] = {"wrong": (res - cor) / len(corpus),
                         "coverage": res / len(corpus),
                         "soundness": (cor / res) if res else None,
                         "joint": cor / len(corpus)}
        out[str(p)] = row
    return out


def tail_truncation(corpus, sup, named, fractions=(0.0, 0.05, 0.10, 0.20, 0.40)):
    """Tail truncation: the last ceil(p * n) spans of each trajectory are lost, as
    when an exporter or collector stops before the session ends. Spec entries are
    (G, mode, gap_aware, use_head); use_head supplies the terminal commitment (the
    hash of the last span written) to the resolver."""
    from math import ceil
    out = {}
    for p in fractions:
        row = {}
        for name, spec in named.items():
            G, mode, gap_aware, use_head = spec
            res = cor = 0
            for t in corpus:
                det = FAMILIES[t.family][0]
                full = project(sup[t.tid], G)
                k = ceil(p * len(full))
                rows = full[:len(full) - k] if k else full
                head = full[-1].get("evidence.hash") if (use_head and full) else None
                ok, ans = resolve(det, rows, G, question(t), mode, gap_aware, head)
                if ok:
                    res += 1
                    cor += (ans == t.truth[det])
            row[name] = {"wrong": (res - cor) / len(corpus),
                         "coverage": res / len(corpus),
                         "soundness": (cor / res) if res else None,
                         "joint": cor / len(corpus)}
        out[str(p)] = row
    return out


def factorial_summary(tab, L):
    rows = {}
    for G in ALL_CONFIGS:
        for mode in MODES:
            per, joint = config_outcome(tab, G, mode)
            rows[(mode, G)] = (joint, per)
    return rows


def minimal_sets(rows, L, mode):
    full = [G for G in ALL_CONFIGS if rows[(mode, G)][0] >= 1 - 1e-12]
    if not full:
        return {"n_fully_adequate": 0}
    kmin = min(len(G) for G in full)
    by_card = sorted([key(G) for G in full if len(G) == kmin])
    cheapest = min(full, key=lambda G: config_bytes(L, G))
    # groups present in every fully adequate configuration are necessary
    necessary = [g for g in GROUPS if all(g in G for G in full)]
    return {"n_fully_adequate": len(full), "min_cardinality": kmin,
            "min_cardinality_sets": by_card, "cheapest": key(cheapest),
            "cheapest_bytes": config_bytes(L, cheapest), "necessary_groups": necessary}


def per_det_minimal(tab, mode):
    out = {}
    for det in DETS:
        full = []
        for S in subsets(RELEVANT[det]):
            v = tab[det][(mode, S)]
            if all(c for _, c in v):
                full.append(S)
        if not full:
            out[det] = []
            continue
        k = min(len(S) for S in full)
        out[det] = sorted(key(S) for S in full if len(S) == k)
    return out


def corpus_run(seed):
    corpus = build_corpus(N_PER_FAMILY, seed=seed)
    sup = {t.tid: superset(t) for t in corpus}
    tab = det_table(corpus, sup)
    return corpus, sup, tab


def main():
    t0 = time.time()
    corpus, sup, tab = corpus_run(SEED)
    L = ledgers(corpus, sup)
    rows = factorial_summary(tab, L)

    # 1. reproduction of AdequacyBench on the shared configurations
    adq, _ = adq_run.evaluate(corpus)
    repro = {}
    for name, G in CONFIGS.items():
        per, joint = config_outcome(tab, G, "any")
        same = all(abs(per[d]["coverage"] - adq[d]["cond"][name]["coverage"]) < 1e-12 and
                   per[d]["soundness"] == adq[d]["cond"][name]["soundness"] for d in DETS)
        repro[name] = {"joint": joint, "matches_adequacybench": same,
                       "bytes_per_traj": config_bytes(L, G)}
    bare = sum(sum(adq[d]["cond"]["BARE"]["_joint_vec"]) for d in DETS) / len(corpus)
    repro["BARE"] = {"joint": bare}

    # 2. brute-force verification of the projection
    rng = random.Random(1)
    sample = list(CONFIGS.values()) + rng.sample(ALL_CONFIGS, 40)
    bf = brute_force_check(corpus, sup, tab, sample)

    # 3. minimal sets
    mins = {m: minimal_sets(rows, L, m) for m in MODES}
    pdm = {m: per_det_minimal(tab, m) for m in MODES}

    # 4. Shapley
    shap = {}
    for mode in MODES:
        val = {G: rows[(mode, G)][0] for G in ALL_CONFIGS}
        shap[mode] = {"pooled": shapley(val)}
        for det in DETS:
            vd = {G: rows[(mode, G)][1][det]["joint"] for G in ALL_CONFIGS}
            shap[mode][det] = shapley(vd)
    # pairwise interactions on pooled joint (checkable), from the empty base and from GUARD
    def jt(G, mode="checkable"):
        return rows[(mode, frozenset(G))][0]
    inter = {}
    for a, b in [("L", "E"), ("S", "E"), ("R", "B"), ("L", "S")]:
        for base_name, base in [("OTEL", set()), ("GUARD", set(GOVERNANCE) - {a, b})]:
            j00 = jt(base); j10 = jt(base | {a}); j01 = jt(base | {b}); j11 = jt(base | {a, b})
            inter[f"{a}x{b}@{base_name}"] = {"none": j00, a: j10, b: j01, "both": j11,
                                             "interaction": j11 - j10 - j01 + j00}

    # 5. Pareto fronts
    fronts = {m: pareto([(config_bytes(L, G), rows[(m, G)][0], key(G)) for G in ALL_CONFIGS])
              for m in MODES}

    # 6. named designs
    min_check = frozenset(mins["checkable"]["cheapest"])
    min_any = frozenset(mins["any"]["cheapest"])
    named = {"OTEL": (CONFIGS["OTEL"], "any"), "GUARD": (CONFIGS["GUARD"], "any"),
             "TYPED": (CONFIGS["TYPED"], "any"),
             "MIN-CHECK": (min_check, "checkable"),
             "MIN-ASSERT": (min_any, "any"),
             "MIN-CHECK+K": (min_check | {"K"}, "any")}
    named_out = {}
    for name, (G, mode) in named.items():
        per, joint = config_outcome(tab, G, mode)
        mc = measured_cost(corpus, sup, G)
        named_out[name] = {"groups": key(G), "mode": mode, "joint": joint,
                           "joint_ci": wilson(round(joint * len(corpus)), len(corpus)),
                           "per_det": {d: {k: v for k, v in per[d].items() if not k.startswith("_")}
                                       for d in DETS},
                           "bytes_per_traj_additive": config_bytes(L, G),
                           "fields_per_span": config_fields(L, G), **mc}
    deg_named = {"OTEL": named["OTEL"], "GUARD": named["GUARD"],
                 "TYPED (gap-unaware)": (CONFIGS["TYPED"], "any", False),
                 "TYPED": (CONFIGS["TYPED"], "any", True),
                 "MIN-CHECK": named["MIN-CHECK"],
                 "MIN-CHECK+H": (min_check | {"H"}, "checkable", True),
                 "MIN-ASSERT": named["MIN-ASSERT"],
                 "MIN-ASSERT+H": (min_any | {"H"}, "any", True)}
    deg = degradation(corpus, sup, deg_named)
    tail_named = {"TYPED (no H)": (CONFIGS["TYPED"] - {"H"}, "any", False, False),
                  "TYPED (H)": (CONFIGS["TYPED"], "any", True, False),
                  "TYPED (H + head)": (CONFIGS["TYPED"], "any", True, True),
                  "MIN-CHECK+H": (min_check | {"H"}, "checkable", True, False),
                  "MIN-CHECK+H + head": (min_check | {"H"}, "checkable", True, True),
                  "MIN-ASSERT+H": (min_any | {"H"}, "any", True, False),
                  "MIN-ASSERT+H + head": (min_any | {"H"}, "any", True, True)}
    tail = tail_truncation(corpus, sup, tail_named)
    for n in ("MIN-CHECK+H", "MIN-ASSERT+H"):
        G, mode = deg_named[n][0], deg_named[n][1]
        named_out[n] = {"groups": key(G), "mode": mode,
                        "bytes_per_traj_additive": config_bytes(L, G),
                        "fields_per_span": config_fields(L, G), **measured_cost(corpus, sup, G)}

    # 7. where the governance bytes go
    gov = {g: L["group_bytes_per_traj"][g] for g in GOVERNANCE}
    gov_total = sum(gov.values())

    # a per-span sequence counter detects the same interior gaps as the hash chain
    # (without integrity); its exact serialised cost, for comparison with H
    from .schema import field_bytes
    ctr = sum(field_bytes("evidence.seq", i) for t in corpus for i in range(len(sup[t.tid])))
    gov_counter_bytes = ctr / len(corpus)
    # the terminal commitment is one record per session: span count and last hash
    head_bytes = statistics.mean(field_bytes("evidence.chain.count", len(sup[t.tid]))
                                 + field_bytes("evidence.chain.head",
                                               project(sup[t.tid], CONFIGS["TYPED"])[-1]
                                               .get("evidence.hash"))
                                 for t in corpus)

    # 8. seed robustness of the structural results
    robust = {}
    for s in [1, 2, 3, 4]:
        c2, s2, t2 = corpus_run(s)
        L2 = ledgers(c2, s2)
        r2 = factorial_summary(t2, L2)
        robust[str(s)] = {m: minimal_sets(r2, L2, m) for m in MODES}
        robust[str(s)]["shapley_checkable"] = shapley({G: r2[("checkable", G)][0]
                                                      for G in ALL_CONFIGS})
        robust[str(s)]["joint_named"] = {n: config_outcome(t2, G, m)[1]
                                         for n, (G, m) in named.items()}

    res = {"config": {"seed": SEED, "n_per_family": N_PER_FAMILY,
                      "n_trajectories": len(corpus), "n_groups": len(GROUPS),
                      "n_configurations": len(ALL_CONFIGS), "group_names": NAMES,
                      "total_steps": sum(t.n_steps() for t in corpus)},
           "reproduction": repro, "projection_check": bf,
           "cost_ledger": L, "governance_bytes": {"by_group": gov, "total": gov_total,
                                "sequence_counter_bytes": gov_counter_bytes},
           "minimal_sets": mins, "per_determination_minimal": pdm,
           "shapley": shap, "interactions": inter, "pareto": fronts,
           "named": named_out, "degradation": deg,
           "tail_truncation": tail, "chain_head_bytes_per_traj": head_bytes,
           "seed_robustness": robust}
    # compact table of the whole factorial
    res["factorial"] = [{"config": key(G), "n_groups": len(G),
                         "bytes": round(config_bytes(L, G), 2),
                         "joint_any": rows[("any", G)][0],
                         "joint_checkable": rows[("checkable", G)][0]} for G in ALL_CONFIGS]
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    return res


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ["reproduction", "projection_check", "minimal_sets",
                                         "per_determination_minimal", "governance_bytes"]},
                     indent=1, default=str))
    print("runtime", round(r["runtime_s"], 1), "s")
