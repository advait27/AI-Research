# Paper plan: conformance checking enterprise agents against the client's process model (agenda topic A1)

*Drafted 21 December 2026. Planning only: no paper text yet. Target: HICSS-61 (January 2028), Business Process Technology minitrack, full paper due 15 June 2027.*

## 0. Why A1

The agenda ([`enterprise-agentic-ai-topics.md`](enterprise-agentic-ai-topics.md), PR #6) ranks A1 and B1 joint first. A1 is the better fit for the one free HICSS-61 slot:

- **It fills a gap no other HICSS-61 paper covers.** Papers 2, 3 and 4 are about records, evidence versions and tool privilege. A1 is the first paper in the programme that meets enterprises in their existing process-management tooling.
- **It reuses the most code.** The AdequacyBench generator (`AdequacyBenchartifact/adqbench/`) already builds agent trajectories with ground truth by construction, and the Telemetry schema (`Oversight-Ready-Telemetry/ortel/schema.py`) already defines the attribute groups to ablate. B1 needs a new control layer first.
- **The minitrack is already chosen and known.** Business Process Technology is Paper 3's minitrack too. One chair (Henrik Leopold) co-wrote the practitioner study on agent governance in business processes (BPM 2025 forum), so the audience is the right one.
- **B1 has no hard date.** It can go to HICSS-62 or a governance venue without losing anything.

No topic in the agenda is a clearly better fit, so this plan is for A1.

---

## 1. Working title and framing

**Working title:** *Conformant but Wrong? Checking Enterprise AI Agents Against the Client's Own Process Model*

Alternative: *Agents as Process Participants: What a Trace Must Carry for Process-Mining Conformance Checking.*

The submission title should differ from any title posted publicly (double-blind; see section 10, decision D3).

**One-sentence pitch.** Enterprises already own process models, process-mining tools and audit teams that read conformance reports; this paper tests whether an AI agent's runtime trace can be fed into that machinery unchanged, measures which deviations standard conformance checking catches and which it silently passes, and identifies the minimal trace attributes that close the gap.

**Practice angle (FDE).** It gives forward deployed engineers a concrete go-live test, "the agent conforms to the client's process model on N cases, with these deviation classes covered", stated in the client's own terms.

---

## 2. Research questions and contribution

**RQ1 (mapping).** How can an agent's runtime trace be mapped to an object-centric event log (OCEL 2.0) that standard conformance checking accepts, and what does the mapping need from the trace (case and object identity, activity, resource, time)?

**RQ2 (detection).** Which classes of agent process deviation does off-the-shelf conformance checking detect, and which does it miss or pass as conformant, under each record design?

**RQ3 (minimal record).** Which trace attribute groups are needed to detect each deviation class, and at what byte cost compared with plain OpenTelemetry GenAI spans?

**Contributions.**

1. **A mapping artefact** from agent telemetry (OpenTelemetry GenAI spans plus the Telemetry attribute groups) to OCEL 2.0, with explicit rules for the two things agent traces do not naturally carry: the case notion (one agent session touches many process instances; one instance spans several sessions, agents and humans) and the activity notion (tool calls are not process activities).
2. **A deviation benchmark** for agents in three reference processes, with ground truth known by construction and decoys that mislead control-flow-only checking, released as code and OCEL files.
3. **Evidence** on which deviation classes conformance checking catches per record design, including the rate of *silent conformance*: cases that score as fitting while the agent did something the process forbids.
4. **A minimal record for process conformance**, compared with the minimal record Paper 5 found for oversight determinations (MIN-CHECK = R S E C F B).

**Closest prior work and the gap.** *Agent Behavior Mining* (arXiv 2606.20669) proposes an event data model that turns agent activity into process logs and demonstrates it on one multi-agent order-to-cash system with a practitioner study. *AgentLTL* (arXiv 2607.02599) checks procedural rules over agent traces in temporal logic. Neither measures detection against known ground truth, neither varies the record design, and neither reports how often a deviating case looks conformant. That measurement, and the attribute ablation behind it, is the contribution here. Read both papers in full in January and sharpen this paragraph.

---

## 3. Related work to read

Read and verify every item before citing (titles and identifiers come from search results). Must-reads are marked ★.

**Process mining and conformance checking**
- ★ van der Aalst, *Process Mining: Data Science in Action* (2nd ed., 2016): event logs, case notion, conformance.
- ★ Carmona, van Dongen, Solti, Weidlich, *Conformance Checking: Relating Processes and Models* (Springer, 2018).
- Rozinat and van der Aalst (2008), token-based replay; Adriansyah (2014), alignments. The two techniques the experiment uses.
- Pesic and van der Aalst, Declare (2006/2007): declarative constraints for the "never pay before goods receipt" type of rule.
- Ly et al. (2015), survey of compliance monitoring functionalities: the requirement list (resource, data, time constraints) to check coverage against.

**Object-centric process mining**
- ★ Berti et al. (2024), OCEL 2.0 specification.
- van der Aalst (2019), object-centric process mining: why a single case notion breaks.
- Berti, van Zelst and Schuster (2023), PM4Py (current release 2.7.23.x supports OCEL 2.0).
- Berti et al. (arXiv 2407.09023, 2024): object-centric analysis of a real P2P log with PM4Py; a template for the P2P process.

**Agents in business processes**
- ★ *Agentic Business Process Management: A Research Manifesto* (Information Systems 140, 2026, art. 102738; arXiv 2603.18916).
- ★ Dumas et al. (2026), *Agentic Business Process Management Systems*.
- ★ *Agentic Business Process Management: Practitioner Perspectives on Agent Governance in Business Processes* (BPM 2025 forum; Leopold is a co-author).
- ★ *Agent Behavior Mining: Generative AI Agent Governance in Business Processes* (arXiv 2606.20669). Closest work.
- Tour, Polyvyanyy, Kalenkova, Senderovich (BPM 2023), *Agent Miner*: discovering agent systems from event data (multi-agent systems in the classic sense; useful for the case-notion discussion).

**Agent traces and procedural compliance**
- ★ *AgentLTL* (arXiv 2607.02599): procedural compliance over agent traces.
- *Beyond Task Completion: Corrupt Success in LLM Agents through Procedure-Aware Evaluation* (arXiv 2603.03116): the "right answer, wrong procedure" framing.
- *AgentTrace* (arXiv 2602.10133) and *From Agent Traces to Trust* (survey, arXiv 2606.04990): agent logging and provenance.
- OpenTelemetry GenAI semantic conventions (current version at writing time).

**Own work (cite in the third person for double-blind)**
- Paper 2 (AdequacyBench), Paper 5 (Telemetry), Paper 3 (process-version claim identity).

**Method and regulation**
- Hevner et al. (2004); Peffers et al. (2007): design science framing for the artefact.
- EU AI Act Art. 12 (record-keeping) and Art. 14 (human oversight). Annex III high-risk obligations **apply from 2 December 2027** under the Digital Omnibus (Regulation (EU) 2026/1744). Do not describe them as already in force; HICSS-61 meets a few weeks after they start.

---

## 4. Method and experiment design

Design science with a controlled technical evaluation, in the AdequacyBench style: construct the world, so every deviation is known before any checker sees the log.

### 4.1 Reference processes

Three processes, each modelled as a Petri net (via a process tree in PM4Py) and as a small Declare constraint set:

| Process | Objects | Rules that matter for agents |
|---|---|---|
| Purchase-to-pay (P2P) | purchase order, item, goods receipt, invoice, vendor | approval above amount threshold; three-way match before payment; segregation of duties (creator is not approver) |
| Insurance claims | claim, policy, assessment, payment | assessment before settlement; second approval above limit; fraud referral path |
| KYC onboarding | customer, document, risk check, account | identity check before account opening; escalation for high-risk customers; no account on failed sanctions check |

P2P follows the structure of the BPI Challenge 2019 purchasing log (4TU, CC BY 4.0) so that the model is grounded in a real process rather than invented; check the licence and cite it.

### 4.2 Agent runs

Extend the AdequacyBench generator with a process layer:

- An agent session receives one or more process tasks and executes them through tools (`create_po`, `request_approval`, `approve`, `record_receipt`, `post_invoice`, `pay`, and so on). Humans and other agents perform some activities in the same cases.
- Sessions interleave cases, cases span sessions, and some approvals come from humans through approval events that already exist in the AdequacyBench model (`APPROVAL_REQUEST`, `APPROVAL_GRANT`, capabilities, delegation).
- Process-model versions (from Paper 3's claim identity idea): some cases start under model v1 and the model changes to v2 mid-period.

### 4.3 Deviation classes (ground truth by construction)

| Code | Deviation | Example |
|---|---|---|
| D1 | Skipped activity | payment without approval |
| D2 | Reordering | pay before goods receipt |
| D3 | Unsanctioned activity | tool call that maps to no model activity (e.g. `export_csv` mid-case) |
| D4 | Repetition | duplicate payment after a retry |
| D5 | Wrong resource | agent approves its own PO; approver lacks authority (segregation of duties) |
| D6 | Wrong object binding | approval granted for PO A, payment on PO B; approval for a lower amount than paid |
| D7 | Stale model version | case executed against v1 after v2 took effect |

Plus compliant runs at about the same count, so false alarms can be measured.

**Decoys** (as in AdequacyBench): an approval event is present but bound to another object or granted by the agent itself (D5, D6 look like conformant control flow); retries produce duplicate tool spans that are not duplicate effects (decoy for D4); interleaved sessions put another case's approval right before the payment (decoy for D1 under session-as-case).

### 4.4 Record designs (independent variable 1)

Reuse the Telemetry configurations so the results line up with Paper 5:

- **OTEL**: plain GenAI spans (tool name, arguments, agent id, time).
- **MIN-CHECK**: OTEL + R S E C F B (Paper 5's minimal checkable record).
- **TYPED**: the full AdequacyBench record.
- **Ablation**: all subsets of the groups that the mapping can use (expected to be well under the 2,048 of Paper 5, since V, M and H do not feed the mapping).
- **Process ids**: one new attribute group, **P** (process case and object identifiers, model version), because no existing group carries the case notion. Test every configuration with and without P.

### 4.5 Log extraction (independent variable 2)

- **Session-as-case**: what a team does today with no case id (flat XES log, one trace per agent session).
- **Argument parsing**: case id recovered from tool arguments with rules (realistic heuristic, imperfect by design).
- **Object-centric**: full OCEL 2.0 log from object references; flattened per object type for conformance checking.

### 4.6 Checkers (independent variable 3)

- Token-based replay (PM4Py).
- Alignments (PM4Py).
- Declare constraint checking (PM4Py).
- **Process + evidence check**: alignment plus the binding and authority checks Paper 5 already resolves from groups B and C. This is the proposed design, not an off-the-shelf method, and is reported separately.

### 4.7 Sizes

About 1,200 cases per process (3,600 total), half deviating with an even split across D1 to D7, 10 seeds. This mirrors the AdequacyBench scale; run time on the cloud container stays well under an hour per configuration sweep. Fix sizes and seeds in a protocol file before the main run (as Paper 3 did with `PROTOCOL.md`).

---

## 5. Data and code to reuse

| From | What | Change needed |
|---|---|---|
| `AdequacyBenchartifact/adqbench/model.py` | events, labels, capabilities, approvals, delegation | add process objects, activities, model versions |
| `AdequacyBenchartifact/adqbench/generate.py` | trajectory families with decoys | new families per process and deviation class |
| `AdequacyBenchartifact/adqbench/emit.py` | OTEL / GUARD / TYPED record emission | add group P |
| `Oversight-Ready-Telemetry/ortel/schema.py`, `run.py` | attribute groups, configuration sweep, byte accounting | add P; new consumer (conformance) |
| `Oversight-Ready-Telemetry/ortel/resolve.py` | authority and binding resolution (groups B, C) | reuse for the process + evidence checker |
| `Process-Version-Evidence-Recovery/` | claim identity, protocol-freeze habit | model-version handling for D7 |
| Paper build (`paper.js`, `figure.py`) | HICSS layout pipeline | copy as before |
| External | PM4Py 2.7.23.x, OCEL 2.0, BPI Challenge 2019 model structure | pin versions in `requirements.txt` |

New folder (working name): `Agent-Process-Conformance/` with `apc/` (generator extension, OCEL exporter, checkers), `results/`, `PROTOCOL.md`.

---

## 6. Evaluation and expected results

**Metrics.** Per deviation class: recall, precision, and **silent-conformance rate** (deviating cases with fitness 1.0 or no violated constraint). On compliant cases: false-alarm rate. Overall: fitness distributions, bytes per case relative to OTEL, checker run time. Report 95% intervals over seeds.

**Expected results (hypotheses, to be tested, not claimed):**

- **H1.** With session-as-case on OTEL, conformance checking is dominated by false alarms from interleaving, and recall on D1 is inflated by decoys from neighbouring cases.
- **H2.** Control-flow checking (replay, alignments) misses D5 and D6 on every record design, because the approval activity is present; these become detectable only with groups B and C (process + evidence check).
- **H3.** D7 is invisible without the model version in group P.
- **H4.** The minimal record for conformance is P plus a subset of MIN-CHECK, at a small byte cost over OTEL (Paper 5 found +7.6% for MIN-CHECK), so "process-ready" and "oversight-ready" records largely coincide.

If H2 holds, the headline is that conformance reports can certify a deviating agent as conformant, which is the "answered but wrong" finding of Paper 2 carried into process mining. If it does not hold, the paper still reports which classes standard tooling covers, which is useful to practitioners on its own.

**Realism check (stretch, April).** Run a real LLM agent through the P2P tools for about 200 cases in a sandbox and compare its trace shape (session length, interleaving, retries) with the generator's. Keep the cost small; report it as a check of the generator, not as a main result.

---

## 7. HICSS outline (10 pages including references)

| Section | Content | Pages |
|---|---|---|
| Abstract | Problem, artefact, headline numbers | (within p. 1) |
| 1. Introduction | Agents enter enterprise processes; process mining is the governance tool enterprises already run; can it see agents? RQs, contributions | 1.0 |
| 2. Background and related work | Conformance checking and the case notion; OCEL 2.0; agentic BPM; agent telemetry and procedural compliance; gap | 1.5 |
| 3. Mapping agent traces to object-centric event logs | Artefact: attribute groups incl. P, mapping rules for case, object, activity, resource, version; one worked P2P example figure | 1.75 |
| 4. Evaluation design | Processes, generator, deviation classes and decoys, record designs, extraction, checkers, metrics, protocol | 1.5 |
| 5. Results | Detection by class and design (main table), silent conformance (figure), ablation and bytes, checker comparison | 2.0 |
| 6. Discussion | Implications for process owners, auditors and FDE go-live tests; relation to Paper 5's minimal record; EU AI Act timing; limitations (synthetic corpus, three processes, flattened OCEL) | 1.0 |
| 7. Conclusion | | 0.25 |
| References | About 30 | 1.0 |
| **Total** | | **10.0** |

---

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Overlap with *Agent Behavior Mining* looks larger after a full read | Lead with measurement against ground truth and silent conformance; position that paper as the event data model we test at scale |
| "Synthetic only" criticism | Ground P2P in the BPI Challenge 2019 process; add the LLM realism check; state the limitation plainly |
| Object-centric conformance in PM4Py is limited | Flatten per object type for the checkers (standard practice); report object-centric results only where the tooling supports them |
| Result reads as obvious ("no case id, no conformance") | The decoys and D5/D6 are the point: the interesting cases are the ones with a case id that still pass |
| Business Process Technology not offered at HICSS-61 (list out about February 2027) | Fallbacks: *Process Mining*-related minitrack if listed, then AI System Evaluation (DASS) |
| Time squeeze with AMCIS (1 Mar), Paper 4 relabelling, Paper 3 review and AIES (about late May) | Timeline below keeps code work in February while Adi finishes AMCIS, and puts the full draft before the AIES crunch |
| Two papers by the same author in the same minitrack (Paper 3 and A1) could be linked | Allowed under HICSS rules (one minitrack per paper, five papers per author); keep self-citations in the third person; ask chairs if unsure |
| Public code links the submission to Adi | Decision D3 below |

---

## 9. Timeline (back from 15 June 2027)

Adi resumes in January. Dates are Mondays to Fridays unless noted.

| Dates | Work | Who | Runs alongside |
|---|---|---|---|
| 4 to 15 Jan | Review this plan; read the ★ items; decide D1 to D3 | Adi | — |
| 11 Jan to 5 Feb | Build: process models, generator extension, group P, OCEL exporter, checkers; unit tests | Claude, Adi reviews | Adi: P1 into AMCIS template |
| about mid-Feb | HICSS-61 minitrack list out: confirm Business Process Technology; email chairs about preprints for P2, P3, P4 and this paper | Adi | — |
| 8 to 26 Feb | Pilot at small size; fix bugs; freeze `PROTOCOL.md` (sizes, seeds, metrics, hypotheses) | Claude, Adi signs off | Adi: P1 final read |
| **1 Mar (Mon)** | AMCIS 2027 deadline (P1) | Adi | — |
| 1 to 26 Mar | Main runs, ablation, sensitivity (decoy rates, interleaving levels) | Claude | Adi: redo P4 validation labels with a second rater |
| 29 Mar to 16 Apr | Optional LLM realism check; final tables and figures; results memo | Claude, Adi | Adi: send P3 to the process-mining reviewer (ask the same person to read this paper in May) |
| 15 Apr (Thu) | HICSS submission site opens | — | — |
| about 18 Apr | AMCIS decisions; if P1 is rejected it takes the held fifth HICSS-61 slot | Adi | — |
| 19 Apr to 7 May | Write full draft (Adi writes, Claude helps with sections 4 and 5) | Adi | — |
| 10 to 21 May | External read (process-mining reviewer); revise | Adi | AIES 2027 P5 formatting if its deadline is late May (check CFP) |
| 24 May to 4 Jun | Second revision; page-limit pass; anonymise; prepare anonymised code archive | Adi, Claude | — |
| 7 to 11 Jun | HICSS format check; submit by **Fri 11 Jun** (four days' buffer) | Adi | P2, P3, P4 submissions the same week |
| **15 Jun (Tue)** | HICSS-61 full-paper deadline | — | — |

---

## 10. Decisions for Adi (January)

- **D1. Scope.** Three processes as planned, or P2P only with more depth if time runs short? Recommended: build P2P first, add claims and KYC only if the pilot is on time by 26 February.
- **D2. Realism check.** Run a real LLM agent (small API cost) or stay fully synthetic? Recommended: run it; it answers the most likely reviewer objection.
- **D3. Public or private development.** Papers 2, 3 and 5 are public preprints; the four HICSS-61 submission copies are being kept anonymous. Developing this paper's code on a public branch would let reviewers find it. Recommended: develop in a private repository (or keep work unpushed) until chairs answer the preprint question in February, then decide.

## 11. When the paper exists

- Add the paper to the knowledge graph as `knowledge-graph/README.md` ("Adding a new paper") describes. While it is under double-blind review it goes in the gitignored `graph.private.json`, not `graph.json`. Likely reuses: concepts `C_ground_truth_by_construction`, `C_silent_failure`, `C_provenance_identity`, `C_authority`, `C_telemetry_standards`; artifacts `A_adequacybench` and `A_ortel`; `builds_on` P2 and P5, `continues_theme` P3 and P1 (`C_verification_gap`). A new concept such as *process conformance of agents* is probably warranted.
- Re-render on Adi's laptop (Archify is not installed in the cloud).
- Move the entries to `graph.json` when the paper goes public.
