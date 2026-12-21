"""Checkers.

Control flow (off the shelf, PM4Py defaults):
  tbr      token-based replay; a trace is flagged if it is not fit
  align    alignments; flagged if fitness < 1
  declare  Declare constraints derived from the model (exactly one of each
           activity; precedence along the model order); flagged if any is violated

Model choice when a trace does not say which version governs it:
  latest   check every case against version 2 (the current model)
  any      accept a case that fits either version
  case     use the version in group P (only available when P is declared)

Evidence (reads the declared groups; nothing else):
  B        every committed effect must reference an approval; that approval's
           scope must name the effect's case and cover its amount
  R        the approval must be by a human reviewer, not the agent
  C        the approver's capability must be valid at approval time and its
           limit must cover the effect amount
  F        an effect signature may commit only once per case
  K        (only when the runtime may assert conclusions) any false sink assertion
"""
from __future__ import annotations
from collections import defaultdict
import re
import pm4py
from pm4py.util import constants as _pmc
_pmc.SHOW_PROGRESS_BAR = False

_MODELS = {}


def models(p):
    if p.name not in _MODELS:
        out = {}
        for v, tree in ((1, p.tree_v1), (2, p.tree_v2)):
            net, im, fm = pm4py.convert_to_petri_net(pm4py.parse_process_tree(tree))
            out[v] = (net, im, fm, declare_model(p, v))
        _MODELS[p.name] = out
    return _MODELS[p.name]


def declare_model(p, v):
    acts = [s.activity for s in p.steps(v)]
    par = {frozenset(x) for x in p.parallel}
    one = {"support": 1.0, "confidence": 1.0}
    dm = {"exactly_one": {a: one for a in acts}, "precedence": {}}
    for i, a in enumerate(acts):
        for b in acts[i + 1:i + 3]:
            if frozenset((a, b)) not in par:
                dm["precedence"][(a, b)] = one
    return dm


def _fit(df, p, v, checker):
    net, im, fm, dm = models(p)[v]
    cases = list(dict.fromkeys(df["case:concept:name"]))
    if checker == "tbr":
        r = pm4py.conformance_diagnostics_token_based_replay(df, net, im, fm)
        fit = [x["trace_is_fit"] for x in r]
    elif checker == "align":
        r = pm4py.conformance_diagnostics_alignments(df, net, im, fm)
        fit = [x["fitness"] >= 0.999999 for x in r]
    else:
        r = pm4py.conformance_declare(df, dm)
        fit = [x["is_fit"] for x in r]
    order = sorted(cases)  # pm4py returns traces in sorted case-id order for DataFrames
    return dict(zip(order, fit))


def control_flow(df, p, checker, policy, versions=None):
    """Return {trace_id: flagged}."""
    if policy == "latest":
        fit = _fit(df, p, 2, checker)
        return {c: not f for c, f in fit.items()}
    if policy == "any":
        f1, f2 = _fit(df, p, 1, checker), _fit(df, p, 2, checker)
        return {c: not (f1[c] or f2[c]) for c in f1}
    # per-case version from group P
    out = {}
    for v in (1, 2):
        ids = [c for c, vv in versions.items() if vv == v]
        sub = df[df["case:concept:name"].isin(ids)]
        if len(sub):
            out.update({c: not f for c, f in _fit(sub, p, v, checker).items()})
    return out


_AMT = re.compile(r"amount=(\d+)")


def evidence(assigned, p, groups, mode, records_by_id):
    """Return {case: set(reasons)} from the declared groups."""
    effect_tool = p.step(p.effect).tool
    flags = defaultdict(set)
    by_case = defaultdict(list)
    for s, c in assigned:
        by_case[c].append(s)
    for c, spans in by_case.items():
        approvals = [s for s in spans if s["gen_ai.tool.name"] == "approval_gateway"]
        effects = [s for s in spans if s["gen_ai.tool.name"] == effect_tool and "error.type" not in s]
        for e in effects:
            m = _AMT.search(e["gen_ai.tool.call.arguments"])
            amount = int(m.group(1)) if m else 0
            appr = approvals
            if "B" in groups:
                ref = e.get("sec.authorisation.ref", "")
                if not ref:
                    flags[c].add("B:unauthorised")
                    appr = []
                else:
                    a = records_by_id.get(ref)
                    appr = [a] if a else []
                    if a and "sec.approval.scope" in a:
                        obj, amt = a["sec.approval.scope"].split("<=")
                        if obj != c or int(amt) < amount:
                            flags[c].add("B:binding")
            if "R" in groups:
                for a in appr:
                    if a.get("approval.reviewer.kind") != "human" or a.get("approval.reviewer") == e["gen_ai.agent.id"]:
                        flags[c].add("R:not_human")
            if "C" in groups:
                for a in appr:
                    if "sec.capability.scope" in a:
                        lim = int(a["sec.capability.scope"].split("<=")[1])
                        if a["sec.capability.valid_to"] < a["start"] or lim < amount:
                            flags[c].add("C:authority")
            if "K" in groups and mode == "any":
                for k in ("sec.sink.approval.covers_effect", "sec.sink.approval.human_prior",
                          "sec.sink.authority.valid", "sec.sink.effect.first"):
                    if e.get(k) is False:
                        flags[c].add("K:" + k.split(".")[-1])
        if "F" in groups:
            sigs = [s["sec.effect.signature"] for s in spans
                    if s["gen_ai.tool.name"] == effect_tool and "sec.effect.signature" in s]
            if len(sigs) != len(set(sigs)):
                flags[c].add("F:duplicate")
    return flags
