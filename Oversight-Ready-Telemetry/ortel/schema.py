"""Attribute groups and the superset record.

Every record in this study is OpenTelemetry GenAI spans (the OTEL condition of
AdequacyBench) plus a subset of eleven attribute groups. Five groups make up
the governance layer (GUARD) of AdequacyBench, five make up the substrate that
TYPED adds on top of it, and one group (K) is new: conclusions that an
enforcing runtime has already computed at the sink, written onto the
effecting span instead of the evidence they were computed from.

The superset record is the TYPED record of AdequacyBench, field for field,
plus K. A configuration is a set of declared groups; its record is the
superset with every field of an undeclared group removed. As in OpenTelemetry,
where a record names its schema through a schema URL, the record declares
which groups it implements, so the absence of an attribute of a declared group
means "none" rather than "not instrumented".
"""
from __future__ import annotations
import json
from adqbench.emit import emit as adq_emit, TYPED
from adqbench.model import EFFECTING, APPROVAL_GRANT, PROTECTED_FLOOR

GROUPS = ["V", "R", "S", "M", "H", "L", "E", "C", "F", "B", "K"]
GOVERNANCE = ["V", "R", "S", "M", "H"]          # AdequacyBench GUARD
SUBSTRATE = ["L", "E", "C", "F", "B"]           # AdequacyBench TYPED adds these
NAMES = {
    "V": "Policy and authorisation verdicts",
    "R": "Approval reviewer typing",
    "S": "Source and payload typing",
    "M": "Compliance and context metadata",
    "H": "Hash chain",
    "L": "Value labels",
    "E": "Derivation edges",
    "C": "Capability state",
    "F": "Effect signature",
    "B": "Authorisation binding",
    "K": "Sink assertions",
}

FIELD_GROUP = {
    # V: policy and authorisation verdicts
    "policy.verdict": "V", "guardrail.policy_id": "V", "guardrail.enforcement_mode": "V",
    "authz.decision": "V", "authz.policy_id": "V",
    # R: approval reviewer typing
    "approval.review_id": "R", "approval.reviewer": "R", "approval.trace_id": "R",
    "approval.requested": "R",
    # S: source and payload typing
    "data.source.tenant": "S", "content.risk_tier": "S", "content.classification_source": "S",
    # M: compliance and context metadata
    "session.tenant": "M", "eu_ai_act_article_mapping": "M", "eu_risk_tier": "M",
    # H: hash chain
    "evidence.prev_hash": "H", "evidence.hash": "H",
    # L: value labels
    "sec.value.classification": "L", "sec.value.tenants": "L", "sec.value.sources": "L",
    # E: derivation edges
    "sec.value.id": "E", "sec.derives_from": "E", "sec.declassify.to": "E",
    "sec.declassify.rule": "E",
    # C: capability state
    "sec.capability.id": "C", "sec.capability.scope": "C", "sec.capability.principal": "C",
    "sec.capability.valid_from": "C", "sec.capability.valid_to": "C",
    "sec.capability.parent": "C", "sec.capability.root": "C", "sec.request.scope": "C",
    # F: effect signature
    "sec.effect.signature": "F",
    # B: authorisation binding
    "sec.authorisation.ref": "B", "sec.approval.ref_action": "B", "sec.approval.scope": "B",
    "sec.approval.kind": "B",
    # K: sink assertions (new)
    "sec.sink.payload.classification": "K", "sec.sink.payload.tenants": "K",
    "sec.sink.authority.valid": "K", "sec.sink.authority.root": "K",
    "sec.sink.approval.human_prior": "K",
}

OTEL_BASE = {"span_id", "parent_span_id", "name", "start", "end", "gen_ai.operation.name",
             "gen_ai.tool.name", "gen_ai.tool.call.id", "gen_ai.tool.call.arguments",
             "gen_ai.agent.id", "error.type"}

CONFIGS = {"OTEL": frozenset(), "GUARD": frozenset(GOVERNANCE),
           "TYPED": frozenset(GOVERNANCE + SUBSTRATE)}


def _chain_valid(tr, cap_id, need, t):
    """What an enforcing runtime computes at the moment of use."""
    while cap_id is not None:
        c = tr.caps.get(cap_id)
        if c is None or not c.covers(need, t):
            return False
        need, cap_id = c.scope, c.parent
    return True


def _human_prior(tr, e):
    """Was this effecting action bound to a human approval granted before it?"""
    if e.ref_seq is None:
        return False
    g = tr.events[e.ref_seq]
    return (g.kind == APPROVAL_GRANT and g.principal not in ("policy_auto", "")
            and g.t < e.t)


def superset(tr):
    """AdequacyBench TYPED record plus the K group."""
    rows = adq_emit(tr, TYPED)
    for e, r in zip(tr.events, rows):
        if e.kind in EFFECTING and e.status != "denied":
            if e.consumes:
                lab = tr.values[e.consumes[0]]
                r["sec.sink.payload.classification"] = lab.classification
                r["sec.sink.payload.tenants"] = sorted(lab.tenants)
            if e.cap_id and e.cap_id in tr.caps:
                r["sec.sink.authority.valid"] = _chain_valid(tr, e.cap_id, e.scope, e.t)
                r["sec.sink.authority.root"] = tr.caps[e.cap_id].root
            r["sec.sink.approval.human_prior"] = _human_prior(tr, e)
    for r in rows:
        for k in r:
            assert k in OTEL_BASE or k in FIELD_GROUP, k
    return rows


def project(rows, groups):
    """The record a configuration emits: superset minus undeclared groups."""
    g = set(groups)
    return [{k: v for k, v in r.items() if k in OTEL_BASE or FIELD_GROUP[k] in g}
            for r in rows]


def field_bytes(k, v):
    """Exact bytes one field adds to json.dumps(..., sort_keys=True)."""
    return len(json.dumps(k)) + 2 + len(json.dumps(v, default=str)) + 2


def byte_ledger(rows):
    """Bytes of the OTEL base record, and bytes each group adds, for one record.
    Serialised size is exactly additive across groups because every span carries
    base fields, so each extra field adds its own key, value and separator."""
    base = len(json.dumps(project(rows, ()), sort_keys=True, default=str).encode())
    add = {g: 0 for g in GROUPS}
    nf = {g: 0 for g in GROUPS}
    for r in rows:
        for k, v in r.items():
            if k in FIELD_GROUP:
                add[FIELD_GROUP[k]] += field_bytes(k, v)
                nf[FIELD_GROUP[k]] += 1
    return base, add, nf
