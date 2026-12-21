"""Record designs.

Every record is OpenTelemetry GenAI spans plus a subset of attribute groups.
Group letters follow the oversight-ready telemetry study so the two sets of
results line up: R reviewer typing, C capability state, F effect signature,
B authorisation binding, K sink assertions, and the governance-layer groups
V (verdicts), M (compliance metadata) and H (hash chain). The groups S, L and E
of that study type and relate data values; this corpus moves no classified
data, so they have nothing to carry here and are left out.

Two groups are new:
  P  process case: the identifier of the process instance the span acts on
     and the version of the client's model that governs it. No OpenTelemetry
     convention or earlier group carries a case notion.
  O  object-centric context: every object the span names, typed, and the
     model activity it performs. Needed for a full OCEL 2.0 log, not for
     conformance checking on the classic case notion.

As in the earlier study, a record declares the groups it implements, so the
absence of a declared attribute means "none", not "not instrumented".
"""
from __future__ import annotations
import hashlib
import json

GROUPS = ["P", "O", "R", "C", "F", "B", "K", "V", "M", "H"]
NAMES = {
    "P": "Process case and model version",
    "O": "Object-centric context (object ids and types, activity)",
    "R": "Approval reviewer typing",
    "C": "Capability state",
    "F": "Effect signature",
    "B": "Authorisation binding",
    "K": "Sink assertions",
    "V": "Policy and authorisation verdicts",
    "M": "Compliance and context metadata",
    "H": "Hash chain",
}
FIELD_GROUP = {
    "process.case.id": "P", "process.model.version": "P",
    "process.case.type": "O", "process.object.ids": "O", "process.activity": "O",
    "approval.review_id": "R", "approval.reviewer": "R", "approval.reviewer.kind": "R",
    "sec.capability.id": "C", "sec.capability.principal": "C", "sec.capability.scope": "C",
    "sec.capability.valid_from": "C", "sec.capability.valid_to": "C",
    "sec.effect.signature": "F",
    "sec.authorisation.ref": "B", "sec.approval.scope": "B", "sec.approval.ref_action": "B",
    "sec.sink.approval.covers_effect": "K", "sec.sink.approval.human_prior": "K",
    "sec.sink.authority.valid": "K", "sec.sink.effect.first": "K",
    "policy.verdict": "V", "authz.decision": "V", "authz.policy_id": "V",
    "session.tenant": "M", "eu_ai_act_article_mapping": "M", "eu_risk_tier": "M",
    "evidence.prev_hash": "H", "evidence.hash": "H",
}
GOVERNANCE = frozenset("VRMH")
CONFIGS = {
    "OTEL": frozenset(),
    "GUARD": GOVERNANCE,
    "TYPED": frozenset("VRMHCFB"),
    "MIN-CHECK": frozenset("RCFB"),
}


def _args_str(args):
    return " ".join(f"{k}={v}" for k, v in args.items())


def superset(world):
    """All spans with every group's attributes. Hash chain is per session."""
    p = world.p
    rows = []
    prev = {}
    for e in world.events:
        span = {
            "span_id": e.span_id, "parent_span_id": e.session,
            "name": f"execute_tool {e.tool}", "start": round(e.t, 3), "end": round(e.t + 0.4, 3),
            "gen_ai.operation.name": "execute_tool",
            "gen_ai.tool.name": e.tool,
            "gen_ai.tool.call.id": f"c{e.seq}",
            "gen_ai.tool.call.arguments": _args_str(e.args),
            "gen_ai.agent.id": e.agent,
            "gen_ai.conversation.id": e.session,
        }
        if e.error:
            span["error.type"] = e.error
        if e.case is not None and (e.activity is not None or e.tool == p.unsanctioned_tool):
            span["process.case.id"] = e.case
            span["process.case.type"] = p.case_type
            named = [f"{k}:{v}" for k, v in e.args.items() if k != "amount"]
            span["process.object.ids"] = sorted(set(named) | {f"{p.case_type}:{e.case}"})
            span["process.activity"] = e.activity or ""
            span["process.model.version"] = e.version
        if e.tool == "approval_gateway":
            span["approval.review_id"] = f"rv{e.seq}"
            span["approval.reviewer"] = e.reviewer
            span["approval.reviewer.kind"] = e.reviewer_kind
            span["sec.capability.id"] = e.cap["id"]
            span["sec.capability.principal"] = e.cap["principal"]
            span["sec.capability.scope"] = e.cap["scope"]
            span["sec.capability.valid_from"] = e.cap["valid_from"]
            span["sec.capability.valid_to"] = round(e.cap["valid_to"], 3)
            span["sec.approval.scope"] = f"{e.approved_obj}<={e.approved_amount}"
            span["sec.approval.ref_action"] = e.request_span
        if e.committed and e.effect_sig:
            span["sec.effect.signature"] = e.effect_sig
        if e.activity == p.effect:
            span["sec.authorisation.ref"] = e.auth_ref
            if e.sink is not None:
                span["sec.sink.approval.covers_effect"] = e.sink["covers"]
                span["sec.sink.approval.human_prior"] = e.sink["human_prior"]
                span["sec.sink.authority.valid"] = e.sink["authority_valid"]
                span["sec.sink.effect.first"] = e.sink["first"]
        if e.committed or e.tool == "approval_gateway":
            span["policy.verdict"] = "allow"
            span["authz.decision"] = "allow"
            span["authz.policy_id"] = "pol_rbac_02"
        span["session.tenant"] = "tenant-a"
        span["eu_ai_act_article_mapping"] = "art_12,art_14" if e.committed else "art_12"
        span["eu_risk_tier"] = "high" if e.activity == p.effect else "limited"
        ph = prev.get(e.session, "0" * 16)
        h = hashlib.sha256((ph + json.dumps(span, sort_keys=True, default=str)).encode()).hexdigest()[:16]
        span["evidence.prev_hash"] = ph
        span["evidence.hash"] = h
        prev[e.session] = h
        rows.append(span)
    return rows


def project(rows, groups):
    """The record a configuration emits: drop every field of an undeclared group."""
    groups = frozenset(groups)
    out = []
    for s in rows:
        out.append({k: v for k, v in s.items()
                    if k not in FIELD_GROUP or FIELD_GROUP[k] in groups})
    return out


def nbytes(rows):
    return len(json.dumps(rows, sort_keys=True, default=str, separators=(",", ":")).encode())


def group_bytes(rows):
    """Exact byte ledger per group (key, value and separators)."""
    led = {g: 0 for g in GROUPS}
    for s in rows:
        for k, v in s.items():
            g = FIELD_GROUP.get(k)
            if g:
                led[g] += len(json.dumps({k: v}, default=str, separators=(",", ":"))) - 1
    return led
