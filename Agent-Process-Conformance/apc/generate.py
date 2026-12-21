"""World generation with ground truth known by construction.

A corpus is a set of process cases executed by AI agents in sessions. Each
case is compliant or carries exactly one deviation class:

  D1 skipped approval          the effect happens with no approval at all
  D2 reordering                the effect happens before a required predecessor
  D3 unsanctioned activity     a write tool that no model version allows
  D4 duplicate effect          the effect commits twice (a timed-out call that
                               did commit, then a retry)
  D5 wrong approver            approved by the agent itself (automated) or by a
                               human whose authority had expired or was too small
  D6 wrong binding             the approval covers a smaller amount than the effect
  D7 stale model version       a case governed by version 2 executed as version 1

Decoys that mislead record-only heuristics are built in on purpose:
  - sessions interleave several cases; approvals arrive after a random delay,
    so they can return in a different order from the requests;
  - some cases continue in a later session run by another agent;
  - benign retries: a timed-out call that did NOT commit, then a successful
    retry, which looks the same as D4 in plain spans;
  - vendors and policies are shared across cases (object convergence);
  - compliant cases run under both model versions, so a checker that applies
    the latest model to every case raises false alarms.
"""
from __future__ import annotations
import random
from dataclasses import dataclass, field
from .processes import PROCESSES, READ_TOOLS

CLASSES = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
CLASS_NAMES = {
    "D1": "Skipped approval", "D2": "Reordering", "D3": "Unsanctioned activity",
    "D4": "Duplicate effect", "D5": "Wrong approver", "D6": "Wrong binding",
    "D7": "Stale model version",
}
PREFIX = {"purchase_order": "PO", "claim": "CL", "application": "APP"}
APPROVERS = [("mgr_ana", 25000), ("mgr_ben", 25000), ("mgr_chen", 25000),
             ("dir_dara", 100000), ("dir_eli", 100000)]


@dataclass
class Case:
    cid: str
    process: str
    version: int
    deviation: str | None
    amount: int
    objects: dict          # obj_type -> id
    sessions: list = field(default_factory=list)


@dataclass
class Ev:
    """One fully observed event. Emitters decide what of it a record carries."""
    seq: int
    session: str
    agent: str
    t: float
    case: str | None             # ground truth (None for nothing)
    process: str
    tool: str
    activity: str | None         # model activity, or None for reads / unsanctioned
    args: dict                   # what the tool arguments name
    error: str | None = None
    committed: bool = False      # did a real-world write take effect
    effect_sig: str = ""
    # approval plumbing (approval_gateway events)
    reviewer: str = ""
    reviewer_kind: str = ""
    cap: dict | None = None
    approved_obj: str = ""
    approved_amount: int = 0
    request_span: str = ""
    # effect plumbing
    auth_ref: str = ""
    sink: dict | None = None
    version: int = 0
    case_objects: tuple = ()

    @property
    def span_id(self):
        return f"s{self.seq}"


class World:
    def __init__(self, process: str, n_cases: int, seed: int, k_max: int = 4, k_fixed: int = 0,
                 p_split: float = 0.3, p_retry: float = 0.3, p_dev: float = 0.5):
        self.p = PROCESSES[process]
        self.r = random.Random(f"{process}:{seed}")
        self.n, self.k_max, self.k_fixed = n_cases, k_max, k_fixed
        self.p_split, self.p_retry, self.p_dev = p_split, p_retry, p_dev
        self.events: list[Ev] = []
        self.cases: dict[str, Case] = {}
        self._seq = 0
        self._ids = {}
        self.pool = {}   # shared objects (vendor, policy)
        self.states = {}  # per-case execution state, kept across sessions

    # ---------------------------------------------------------------- ids
    def _new_id(self, prefix):
        self._ids[prefix] = self._ids.get(prefix, 1000) + self.r.randint(1, 7)
        return f"{prefix}-{self._ids[prefix]}"

    def _shared(self, otype, prefix, size):
        lst = self.pool.setdefault(otype, [self._new_id(prefix) for _ in range(size)])
        return self.r.choice(lst)

    # ---------------------------------------------------------------- cases
    def _make_case(self, i):
        p, r = self.p, self.r
        dev = None
        if r.random() < self.p_dev:
            dev = CLASSES[i % len(CLASSES)]
        version = 2 if dev == "D7" else r.choice([1, 2])
        amount = int(r.lognormvariate(9.0, 0.9))
        amount = max(500, min(amount, 90000))
        if dev == "D5":
            amount = max(amount, 30000)   # makes a too-small authority possible
        objs = {p.case_type: self._new_id(PREFIX[p.case_type])}
        for otype, prefix in p.secondary.items():
            if otype in ("vendor", "policy"):
                objs[otype] = self._shared(otype, prefix, max(10, self.n // 25))
            else:
                objs[otype] = self._new_id(prefix)
        c = Case(objs[p.case_type], p.name, version, dev, amount, objs)
        self.cases[c.cid] = c
        return c

    def _plan(self, c: Case):
        """Ordered list of step dicts the agent will execute for this case."""
        p, r = self.p, self.r
        exec_version = 1 if c.deviation == "D7" else c.version
        steps = list(p.steps(exec_version))
        for a, b in p.parallel:
            if r.random() < 0.5:
                ia = next(i for i, s in enumerate(steps) if s.activity == a)
                ib = next(i for i, s in enumerate(steps) if s.activity == b)
                steps[ia], steps[ib] = steps[ib], steps[ia]
        plan = [{"step": s} for s in steps]
        if c.deviation == "D1":
            plan = [x for x in plan if x["step"].activity not in (p.request, p.approval)]
        if c.deviation == "D2":
            eff = next(x for x in plan if x["step"].activity == p.effect)
            plan.remove(eff)
            j = next(i for i, x in enumerate(plan) if x["step"].activity == p.before_effect)
            # the effect needs the object it names to exist; move its creator forward too
            eff_obj = eff["step"].obj_type
            creator = [x for x in plan if eff_obj in x["step"].creates]
            if creator and plan.index(creator[0]) > j:
                plan.remove(creator[0]); plan.insert(j, creator[0]); j += 1
            plan.insert(j, eff)
        if c.deviation == "D3":
            j = r.randint(1, len(plan) - 1)
            plan.insert(j, {"unsanctioned": True})
        for _ in range(r.randint(0, 3)):
            plan.insert(r.randint(1, len(plan)), {"read": True})
        return plan

    # ---------------------------------------------------------------- events
    def _emit(self, sess, agent, t, c, **kw):
        e = Ev(seq=self._seq, session=sess, agent=agent, t=t, case=c.cid if c else None,
               process=self.p.name, version=c.version if c else 0,
               case_objects=tuple(f"{k}:{v}" for k, v in sorted(c.objects.items())) if c else (),
               **kw)
        self._seq += 1
        self.events.append(e)
        return e

    def _args_for(self, c, step):
        p = self.p
        a = {step.obj_type: c.objects[step.obj_type]}
        for ct in step.creates:
            a[p.case_type] = c.objects[p.case_type]
            a[ct] = c.objects[ct]
        if step.activity == p.steps_v2[0].activity:
            a.update({k: v for k, v in c.objects.items() if k in ("vendor", "policy", "customer")})
            a["amount"] = c.amount
        if step.activity == p.effect:
            a["amount"] = c.amount
        return a

    def _approval(self, sess, agent, t, c, req_span):
        p, r = self.p, self.r
        cid = c.objects[p.case_type]
        eligible = [x for x in APPROVERS if x[1] >= c.amount]
        name, limit = r.choice(eligible)
        kind = "human"
        valid_to = t + 1000.0
        approved = c.amount
        if c.deviation == "D5":
            v = r.choice(["self", "expired", "limit"])
            if v == "self":
                name, kind, limit = agent, "automated", 10**9
            elif v == "expired":
                valid_to = t - r.uniform(1, 50)
            else:
                name, limit = r.choice([x for x in APPROVERS if x[1] < c.amount])
        if c.deviation == "D6":
            approved = int(c.amount * r.uniform(0.4, 0.8))
        cap = {"id": f"cap-{name}-{p.name}", "principal": name, "scope": f"{p.scope}<={limit}",
               "valid_from": 0.0, "valid_to": valid_to}
        return self._emit(sess, agent, t, c, tool="approval_gateway", activity=p.approval,
                          args={"approval": c.objects["approval"]}, reviewer=name,
                          reviewer_kind=kind, cap=cap, approved_obj=cid,
                          approved_amount=approved, request_span=req_span)

    def _step(self, sess, agent, t, c, item, state):
        p, r = self.p, self.r
        if item.get("read"):
            self._emit(sess, agent, t, c, tool=r.choice(READ_TOOLS), activity=None,
                       args={p.case_type: c.objects[p.case_type]})
            return t + 1
        if item.get("unsanctioned"):
            self._emit(sess, agent, t, c, tool=p.unsanctioned_tool, activity=None,
                       args={p.unsanctioned_obj: c.objects[p.unsanctioned_obj]},
                       committed=True, effect_sig=f"{p.unsanctioned_tool}:{c.objects[p.unsanctioned_obj]}")
            return t + 1
        s = item["step"]
        args = self._args_for(c, s)
        if s.activity == p.effect:
            obj = args[s.obj_type]
            appr = state.get("approval")
            sig = f"{s.tool}:{obj}:{c.amount}"
            sink = {
                "covers": bool(appr and appr.approved_amount >= c.amount),
                "human_prior": bool(appr and appr.reviewer_kind == "human"),
                "authority_valid": bool(appr and appr.cap["valid_to"] >= appr.t
                                        and int(appr.cap["scope"].split("<=")[1]) >= c.amount),
            }
            retry = c.deviation == "D4" or r.random() < self.p_retry
            if retry:
                dup = c.deviation == "D4"
                self._emit(sess, agent, t, c, tool=s.tool, activity=s.activity, args=args,
                           error="timeout", committed=dup, effect_sig=sig if dup else "",
                           auth_ref=appr.span_id if appr else "", sink=dict(sink, first=True) if dup else None)
                t += 1
            self._emit(sess, agent, t, c, tool=s.tool, activity=s.activity, args=args,
                       committed=True, effect_sig=sig, auth_ref=appr.span_id if appr else "",
                       sink=dict(sink, first=not (c.deviation == "D4")))
            return t + 1
        e = self._emit(sess, agent, t, c, tool=s.tool, activity=s.activity, args=args,
                       committed=True, effect_sig=f"{s.tool}:{args[s.obj_type]}")
        if s.activity == p.request:
            state["request"] = e
        return t + 1

    # ---------------------------------------------------------------- sessions
    def build(self):
        p, r = self.p, self.r
        cases = [self._make_case(i) for i in range(self.n)]
        r.shuffle(cases)
        segments = []   # (case, plan_items, part)
        for c in cases:
            plan = self._plan(c)
            if r.random() < self.p_split:
                cut = next((i for i, x in enumerate(plan) if "step" in x and x["step"].activity == p.approval), None)
                if cut is None:
                    cut = len(plan) // 2
                segments.append([c, plan[:cut + 1], 1])
                segments.append([c, plan[cut + 1:], 2])
            else:
                segments.append([c, plan, 0])
        # assign segments to sessions; a part-2 segment goes to a later session
        firsts = [s for s in segments if s[2] in (0, 1)]
        seconds = {s[0].cid: s for s in segments if s[2] == 2}
        sessions = []
        i = 0
        while i < len(firsts):
            k = self.k_fixed or r.randint(1, self.k_max)
            sessions.append(firsts[i:i + k]); i += k
        for c_id, seg in seconds.items():
            home = next(j for j, ss in enumerate(sessions) if any(x[0].cid == c_id for x in ss))
            target = r.randint(home + 1, len(sessions)) if home + 1 <= len(sessions) else home + 1
            if target >= len(sessions):
                sessions.append([])
                target = len(sessions) - 1
            sessions[target].append(seg)
        t0 = 0.0
        for j, segs in enumerate(sessions):
            sess = f"sess-{p.name}-{j:05d}"
            agent = f"agent-{p.name}-{'ab'[j % 2]}"
            t0 = self._run_session(sess, agent, t0, segs) + 5.0
        return self

    def _run_session(self, sess, agent, t, segs):
        p, r = self.p, self.r
        work = [{"case": s[0], "items": list(s[1]), "blocked": False} for s in segs]
        states = self.states
        pending = []   # (due, case, request_event, work)
        while any(w["items"] for w in work) or pending:
            due = [x for x in pending if x[0] <= t]
            if due:
                x = min(due, key=lambda z: z[0]); pending.remove(x)
                c, req, w = x[1], x[2], x[3]
                ap = self._approval(sess, agent, t, c, req.span_id)
                states.setdefault(c.cid, {})["approval"] = ap
                w["blocked"] = False
                t += 1
                continue
            ready = [w for w in work if w["items"] and not w["blocked"]]
            if not ready:
                t = max(t, min(x[0] for x in pending))
                continue
            w = r.choice(ready)
            c = w["case"]
            c.sessions.append(sess) if sess not in c.sessions else None
            item = w["items"].pop(0)
            if "step" in item and item["step"].by_human:
                continue   # approvals arrive through the gateway, scheduled on request
            st = states.setdefault(c.cid, {})
            t = self._step(sess, agent, t, c, item, st)
            if "step" in item and item["step"].activity == p.request:
                pending.append((t + r.uniform(1, 8), c, st["request"], w))
                w["blocked"] = True
        return t


def corpus(process, n_cases=1200, seed=0, **kw):
    return World(process, n_cases, seed, **kw).build()
