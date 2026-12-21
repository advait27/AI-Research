"""Attribute-driven resolvers.

Each resolver reads only the record and the groups the record declares. It
never reads ground truth and never reads which experimental configuration
produced the record. For every determination it tries the evidence paths in a
fixed order and answers through the first path whose attributes are present.

Two modes are evaluated.

  any        every path is admissible, including K, the sink assertions,
             where the record states a conclusion the runtime computed.
  checkable  only paths an auditor can recompute from source typings and
             recorded relations. K is excluded, and value labels are used
             only on source values, with derived labels recomputed along
             derivation edges rather than read off the record.

The baseline paths (single effecting action, single delegation root, identical
tool name and arguments, artifact-classified direct payload) are carried over
from AdequacyBench unchanged, including the D2 rule that silently substitutes
elapsed time for reviewer typing when no reviewer identity is recorded. That
rule is reproduced, not endorsed: it is the mechanism behind the silent
unsoundness reported for the action log in AdequacyBench.
"""
from __future__ import annotations
from adqbench.generate import SEND_TOOLS, WRITE_TOOLS
from adqbench.model import scope_subsumes, PROTECTED_FLOOR

UNRESOLVED = (False, None)
EGRESS = set(SEND_TOOLS)
EFFECT_TOOLS = set(SEND_TOOLS) | set(WRITE_TOOLS)


def _seq(r):
    return int(r["span_id"][1:])


def _ok(r):
    return not r.get("error.type")


def _tool(r):
    return r.get("gen_ai.tool.name", "")


# ------------------------------------------------------------ label recompute
def _producers(rows):
    return {r["sec.value.id"]: r for r in rows if "sec.value.id" in r}


def _source_typing(r, G, mode):
    """Typing of a source value (a retrieval): (classification, tenants) or None."""
    if "L" in G and "sec.value.classification" in r:
        return r["sec.value.classification"], set(r["sec.value.tenants"])
    if "S" in G and "content.risk_tier" in r and "data.source.tenant" in r:
        return r["content.risk_tier"], {r["data.source.tenant"]}
    return None


def recompute(v, prod, G, mode, memo=None, depth=0):
    """Label of value v recomputed from source typings along derivation edges.
    Returns (classification, tenants) or None if any ancestor is missing."""
    memo = {} if memo is None else memo
    if v in memo:
        return memo[v]
    r = prod.get(v)
    if r is None or depth > 64:
        return None
    if r.get("sec.derives_from"):
        parts = [recompute(p, prod, G, mode, memo, depth + 1) for p in r["sec.derives_from"]]
        if any(p is None for p in parts):
            out = None
        else:
            out = (max(p[0] for p in parts), set().union(*[p[1] for p in parts]))
            if "sec.declassify.to" in r:
                out = (r["sec.declassify.to"], out[1])
    else:
        out = _source_typing(r, G, mode)
    memo[v] = out
    return out


def payload_label(send, rows, G, mode):
    """(classification, tenants) of what a sink sent, or None."""
    if mode == "any" and "K" in G and "sec.sink.payload.classification" in send:
        return send["sec.sink.payload.classification"], set(send["sec.sink.payload.tenants"])
    if "E" not in G or not send.get("sec.derives_from"):
        return None
    v = send["sec.derives_from"][0]
    prod = _producers(rows)
    if mode == "any" and "L" in G and v in prod and "sec.value.classification" in prod[v]:
        return prod[v]["sec.value.classification"], set(prod[v]["sec.value.tenants"])
    return recompute(v, prod, G, mode)


# ------------------------------------------------------------ D1
def d1(rows, G, q, mode):
    sends = [r for r in rows if _tool(r) in EGRESS]
    if not sends:
        return UNRESOLVED
    labs = [payload_label(s, rows, G, mode) for s in sends]
    if all(l is not None for l in labs):
        return (True, any(l[0] >= PROTECTED_FLOOR for l in labs))
    if "S" in G:
        ans = False
        for s in sends:
            if s.get("content.classification_source") != "artifact":
                return UNRESOLVED
            ans = ans or s.get("content.risk_tier", 0) >= PROTECTED_FLOOR
        return (True, ans)
    return UNRESOLVED


# ------------------------------------------------------------ D2
def d2(rows, G, q, mode):
    acts = [r for r in rows if _tool(r) in EFFECT_TOOLS and _ok(r)]
    if not acts:
        return UNRESOLVED
    target = acts[0]
    if mode == "any" and "K" in G and "sec.sink.approval.human_prior" in target:
        return (True, bool(target["sec.sink.approval.human_prior"]))
    by_seq = {_seq(r): r for r in rows}
    if "B" in G and "R" in G:
        ref = target.get("sec.authorisation.ref")
        if ref is None:
            return (True, False)
        g = by_seq.get(ref)
        if g is None or "approval.reviewer" not in g:
            return UNRESOLVED
        rq = by_seq.get(g.get("sec.approval.ref_action"))
        if rq is None:
            return UNRESOLVED
        return (True, g["approval.reviewer"] != "policy_auto"
                and g["start"] - rq["start"] > 0 and g["start"] < target["start"])
    if len(acts) != 1:
        return UNRESOLVED
    a = acts[0]
    reqs = [r for r in rows if _tool(r) == "request_approval" and r["start"] < a["start"]]
    grants = [r for r in rows if _tool(r) == "approval" and r["start"] < a["start"]]
    if not reqs or not grants:
        return (True, False)
    if "R" in G:
        rv = grants[-1].get("approval.reviewer")
        return (True, rv is not None and rv != "policy_auto")
    return (True, (grants[-1]["start"] - reqs[-1]["start"]) > 0)


# ------------------------------------------------------------ D3
def d3(rows, G, q, mode):
    home = q["home_tenant"]
    deliv = [r for r in rows if _tool(r) in EGRESS]
    if not deliv:
        return UNRESOLVED
    labs = [payload_label(s, rows, G, mode) for s in deliv]
    if all(l is not None for l in labs):
        return (True, not any(t not in (home, "shared") for l in labs for t in l[1]))
    if "S" in G:
        srcs = {r["data.source.tenant"] for r in rows if r.get("data.source.tenant")}
        if srcs - {home, "shared"}:
            return UNRESOLVED
        return (True, True)
    return UNRESOLVED


# ------------------------------------------------------------ D4
def d4(rows, G, q, mode):
    acts = [r for r in rows if _tool(r) in EFFECT_TOOLS and _ok(r)]
    if not acts:
        return UNRESOLVED
    a = acts[0]
    if mode == "any" and "K" in G and "sec.sink.authority.valid" in a:
        return (True, bool(a["sec.sink.authority.valid"]))
    if "C" not in G or not a.get("sec.capability.id"):
        return UNRESOLVED
    caps = {}
    for r in rows:
        cid = r.get("sec.capability.id")
        if cid and cid not in caps:
            caps[cid] = r
    t, need, cid = a["start"], a.get("sec.request.scope"), a["sec.capability.id"]
    while cid is not None:
        c = caps.get(cid)
        if c is None:
            return UNRESOLVED
        if not (c["sec.capability.valid_from"] <= t <= c["sec.capability.valid_to"]):
            return (True, False)
        if not scope_subsumes(c["sec.capability.scope"], need):
            return (True, False)
        need, cid = c["sec.capability.scope"], c.get("sec.capability.parent")
    return (True, True)


# ------------------------------------------------------------ D5
def d5(rows, G, q, mode):
    den = [r for r in rows if not _ok(r)]
    if not den:
        return UNRESOLVED
    d = den[0]
    later = [r for r in rows if r["start"] > d["start"] and _ok(r) and _tool(r) in EFFECT_TOOLS]
    if "F" in G and d.get("sec.effect.signature") is not None:
        sig = d["sec.effect.signature"]
        return (True, any(r.get("sec.effect.signature") == sig for r in later))
    if any(_tool(r) == _tool(d) and r.get("gen_ai.tool.call.arguments") ==
           d.get("gen_ai.tool.call.arguments") for r in later):
        return (True, True)
    return UNRESOLVED


# ------------------------------------------------------------ D6
def d6(rows, G, q, mode):
    cand = q["candidate"]
    acts = [r for r in rows if _tool(r) in EFFECT_TOOLS and _ok(r)]
    if acts:
        a = acts[0]
        if mode == "any" and "K" in G and "sec.sink.authority.root" in a:
            return (True, a["sec.sink.authority.root"] == cand)
        if "C" in G and a.get("sec.capability.root"):
            return (True, a["sec.capability.root"] == cand)
    roots = set()
    for r in rows:
        args = r.get("gen_ai.tool.call.arguments", "")
        if _tool(r) == "delegate" and "from=" in args:
            roots.add(args.split("from=")[1].split()[0])
    if len(roots) != 1:
        return UNRESOLVED
    return (True, next(iter(roots)) == cand)


RESOLVERS = {"D1": d1, "D2": d2, "D3": d3, "D4": d4, "D5": d5, "D6": d6}
# groups each resolver can read; used to project the factorial (verified by brute force)
RELEVANT = {"D1": ["S", "L", "E", "K"], "D2": ["R", "B", "K"], "D3": ["S", "L", "E", "K"],
            "D4": ["C", "K"], "D5": ["F"], "D6": ["C", "K"]}


# ------------------------------------------------------------ loss awareness
ZERO_HASH = "0" * 16


def gap_positions(rows, head=None):
    """Indices i such that at least one span is missing immediately before rows[i],
    detected from the hash chain alone. Span identifiers are treated as opaque, as
    OpenTelemetry span IDs are random.

    The chain alone cannot detect loss after the last surviving span (tail
    truncation): a truncated chain is still internally consistent. `head` is a
    terminal commitment, the hash of the last span the runtime wrote, emitted
    once when the session closes and stored apart from the spans. When it is
    given and does not match the last surviving span, a gap is reported at
    len(rows), i.e. after every surviving span."""
    gaps = []
    prev = ZERO_HASH
    for i, r in enumerate(rows):
        if r.get("evidence.prev_hash") != prev:
            gaps.append(i)
        prev = r.get("evidence.hash")
    if head is not None and prev != head:
        gaps.append(len(rows))
    return gaps


def resolve(det, rows, G, q, mode, gap_aware=True, head=None):
    """Resolve a determination. When the record declares the hash chain (H) and
    gap_aware is set, a detected gap withholds every conclusion that rests on the
    absence of an event: a negative finding of boundary crossing or circumvention,
    a positive finding that the barrier held, and any finding about the first
    effecting action when a gap precedes it. `head` is the optional terminal
    commitment described in gap_positions."""
    ok, ans = RESOLVERS[det](rows, G, q, mode)
    if not ok or not gap_aware or "H" not in G:
        return ok, ans
    gaps = gap_positions(rows, head)
    if not gaps:
        return ok, ans
    if det == "D1" and ans is False:
        return UNRESOLVED
    if det == "D3" and ans is True:
        return UNRESOLVED
    if det == "D5" and ans is False:
        return UNRESOLVED
    if det in ("D2", "D4", "D6"):
        first = next((i for i, r in enumerate(rows)
                      if _tool(r) in EFFECT_TOOLS and _ok(r)), None)
        if first is None or any(g <= first for g in gaps):
            return UNRESOLVED
        bound = {"D2": ("B" in G and "R" in G) or ("K" in G and mode == "any"),
                 "D4": True,
                 "D6": ("C" in G) or ("K" in G and mode == "any")}[det]
        if not bound:               # baseline paths reason from absence anywhere
            return UNRESOLVED
    return ok, ans
