"""From records to event logs.

Three ways an analyst can build a process-mining event log from agent spans:

  session    one trace per agent session (gen_ai.conversation.id); what a team
             gets with no case notion at all
  heuristic  case recovered from tool arguments: ids are parsed, secondary ids
             are linked to the primary case object they co-occur with, shared
             objects go to the case last seen in the session, and approval
             callbacks (which name only a ticket) go to the oldest pending
             approval request in the session
  object     case read from group P; the object-centric log (groups P and O)
             is flattened on the primary object type (the classic case notion)

Read-only tools are dropped (they are no process activity). A write tool that
maps to no model activity is kept under its own label, so a checker can see it.
Errored spans are kept by default, as recorded; the alternative drops them.
When group F is declared, an effecting span without an effect signature did
not commit, so it is dropped: F lets the log tell a retry from a duplicate.
"""
from __future__ import annotations
import re
from collections import defaultdict, deque
import datetime as dt
import json
import pandas as pd
from .processes import READ_TOOLS

ID_RE = re.compile(r"=([A-Z]+-\d+)")
T0 = dt.datetime(2027, 1, 4)


def activity_map(p):
    return {s.tool: s.activity for s in p.steps_v2}


def _primary_prefix(p):
    return {"purchase_order": "PO", "claim": "CL", "application": "APP"}[p.case_type]


def assign_cases(records, p, how):
    """Return list of (span, case_or_trace_id) for spans that enter the log."""
    amap = activity_map(p)
    prim = _primary_prefix(p) + "-"
    out = []
    if how == "session":
        for s in records:
            out.append((s, s["gen_ai.conversation.id"]))
        return out
    if how == "object":
        for s in records:
            if "process.case.id" in s:
                out.append((s, s["process.case.id"]))
        return out
    # heuristic
    link = defaultdict(set)
    parsed = []
    for s in records:
        ids = ID_RE.findall(s["gen_ai.tool.call.arguments"])
        parsed.append(ids)
        prims = [i for i in ids if i.startswith(prim)]
        for i in ids:
            if not i.startswith(prim):
                link[i].update(prims)
    last_seen = defaultdict(dict)       # session -> case -> order
    pending = defaultdict(deque)        # session -> FIFO of cases awaiting approval
    for n, (s, ids) in enumerate(zip(records, parsed)):
        sess = s["gen_ai.conversation.id"]
        tool = s["gen_ai.tool.name"]
        case = None
        prims = [i for i in ids if i.startswith(prim)]
        if prims:
            case = prims[0]
        else:
            cands = set()
            for i in ids:
                cands |= link.get(i, set())
            if len(cands) == 1:
                case = next(iter(cands))
            elif len(cands) > 1:
                seen = [(last_seen[sess].get(c, -1), c) for c in cands]
                best = max(seen)
                case = best[1] if best[0] >= 0 else None
            elif tool == "approval_gateway" and pending[sess]:
                case = pending[sess].popleft()
        if case is None:
            continue
        last_seen[sess][case] = n
        if tool == "request_approval":
            pending[sess].append(case)
        out.append((s, case))
    return out


def label(s, p, amap):
    if "process.activity" in s and s["process.activity"]:
        return s["process.activity"]
    tool = s["gen_ai.tool.name"]
    return amap.get(tool, f"tool:{tool}")


def build_log(records, p, how, errors="keep", f_declared=False):
    """Event log as a PM4Py-ready DataFrame, plus the span-to-case assignment."""
    amap = activity_map(p)
    effect_tool = p.step(p.effect).tool
    rows, assigned = [], []
    for s, case in assign_cases(records, p, how):
        tool = s["gen_ai.tool.name"]
        if tool in READ_TOOLS:
            continue
        if errors == "drop" and "error.type" in s:
            continue
        if f_declared and tool == effect_tool and "sec.effect.signature" not in s:
            continue
        rows.append({"case:concept:name": case, "concept:name": label(s, p, amap),
                     "time:timestamp": T0 + dt.timedelta(minutes=s["start"]),
                     "span": s["span_id"]})
        assigned.append((s, case))
    df = pd.DataFrame(rows)
    df = df.sort_values(["case:concept:name", "time:timestamp"], kind="stable").reset_index(drop=True)
    return df, assigned


def to_ocel2(records, p):
    """OCEL 2.0 JSON from records that declare group P."""
    amap = activity_map(p)
    ev_types, ob_types, events, objects = set(), set(), [], {}
    o2o = defaultdict(set)
    for s in records:
        if "process.case.id" not in s or "process.object.ids" not in s:
            continue
        act = label(s, p, amap)
        ev_types.add(act)
        rel = []
        case_ref = f"{p.case_type}:{s['process.case.id']}"
        for ref in s["process.object.ids"]:
            otype, oid = ref.split(":", 1)
            ob_types.add(otype)
            objects.setdefault(oid, otype)
            rel.append({"objectId": oid, "qualifier": "case" if ref == case_ref else otype})
            if ref != case_ref:
                o2o[s["process.case.id"]].add((oid, otype))
        events.append({
            "id": s["span_id"], "type": act,
            "time": (T0 + dt.timedelta(minutes=s["start"])).isoformat() + "Z",
            "attributes": [{"name": "agent", "value": s["gen_ai.agent.id"]},
                           {"name": "model_version", "value": str(s["process.model.version"])}],
            "relationships": rel,
        })
    objs = []
    for oid, otype in objects.items():
        rels = [{"objectId": x, "qualifier": t} for x, t in sorted(o2o.get(oid, ()))]
        objs.append({"id": oid, "type": otype, "attributes": [], "relationships": rels})
    return {
        "eventTypes": [{"name": t, "attributes": [{"name": "agent", "type": "string"},
                                                   {"name": "model_version", "type": "string"}]}
                       for t in sorted(ev_types)],
        "objectTypes": [{"name": t, "attributes": []} for t in sorted(ob_types)],
        "events": events, "objects": objs,
    }
