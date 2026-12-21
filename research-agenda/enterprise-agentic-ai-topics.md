# Research agenda: applied AI, forward deployed engineering and enterprise agentic systems

*Drafted 21 December 2026. Replaces the November 2026 list of ten topics as the working agenda.*

From now on every paper in this repository answers one question from a different angle:

> **What does it take to put an AI agent into an enterprise process, keep it there, and prove that it is working?**

This keeps the oversight and evaluation line the existing papers built (AdequacyBench, minimal oversight-ready telemetry, MCP declared privilege, process-version evidence) but points it at deployment practice rather than at records in the abstract. Each topic below is an applied problem that forward deployed engineers (FDEs) and enterprise AI teams face this year, written so that it can become a HICSS paper with code or data released alongside it.

---

## 1. What is happening in enterprise agent deployment (December 2026)

These are the facts the agenda is built on. All were checked by web search on 21 December 2026.

- **Agents ship, then get pulled.** In a Sinch survey, 62% of enterprises have agents live in production and 74% have rolled back or shut down a deployed agent. Only 43% of delivery teams think their AI programme is succeeding, against 60% of executives. ([Sinch / PR Newswire](https://www.prnewswire.com/news-releases/sinch-research-60-of-executives-are-confident-their-ai-programs-are-succeeding-only-43-of-the-teams-delivering-them-agree-302829482.html))
- **Governance is now the named failure cause.** Gartner (May 2026) predicts that by 2027, 40% of enterprises will demote or decommission autonomous agents because of governance failures, and says the root cause is treating governance as binary (locked down or fully trusted) instead of matching it to each agent's autonomy and scope. ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure)) Its earlier forecast is that over 40% of agentic AI projects will be cancelled by the end of 2027. ([Gartner, 2025](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027))
- **Agent sprawl is coming.** Gartner expects the average Fortune 500 firm to run over 150,000 agents by 2028, up from fewer than 15 in 2025. Its six steps for managing that start with an agent inventory and an agent identity, permission and life-cycle model. ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2026-04-28-gartner-identifies-six-steps-to-manage-artificial-intelligence-agent-sprawl))
- **Value is still unproven for most.** MIT NANDA's *GenAI Divide* report (2025) found that 95% of enterprise generative AI pilots showed no measurable financial return. ([Fortune](https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/))
- **FDEs are the delivery layer.** FDE hiring has become one of the fastest-growing AI roles; FDE Pulse tracked 819 open FDE postings across 474 companies in April 2026. ([TechCrunch](https://techcrunch.com/2026/07/30/forward-deployed-engineers-are-the-ai-industrys-latest-talent-obsession/), [FDE Pulse](https://fdepulse.com/insights/top-fde-companies/)) There is still almost no empirical research on how the role works.
- **The EU AI Act timeline moved.** The Digital Omnibus on AI (Regulation (EU) 2026/1744) moved Annex III high-risk obligations from 2 August 2026 to 2 December 2027, and Annex I product obligations to 2 August 2028. ([Trust & Safety Network](https://trustsafety.net/calendar/ai-omnibus-delay)) Papers should stop saying the obligations are "live now"; the right framing is that enterprises have twelve months to build the evidence.
- **HICSS has made room for this work.** The current HICSS track pages list minitracks that fit directly: *Business Process Technology*; *AI Governance, Data Regulation, and Digital Compliance*; *Governing, Developing, and Evaluating LLM-Based Solutions*; *From Implementation to Impact: How AI Adoption Translates into Measurable Organizational Performance*; *Practice-based IS Research*; *Hybrid Intelligence in Organizational Systems* (Organizational Systems and Technology track); and *AI System Evaluation*; *Data Science, Agentic AI, and Machine Learning to Support Business Decisions*; *Human Roles and Skills in AI-based Services* (Decision Analytics and Service Science track). HICSS-61 minitracks are confirmed around February 2027, so check that each one survives.

The pattern across these sources: the bottleneck has moved from "can the model do it" to "can the organisation verify, govern and account for what the agent did". That is the space the existing papers already occupy, so the agenda moves them one step closer to the deployment itself.

---

## 2. Topics by theme

Each topic gives a working title, the research question, why it matters for enterprise and FDE practice, a likely method (design science or empirical, sized for a single author), a candidate HICSS minitrack, and how it connects to the existing papers. Ranks are in section 3.

Paper names used below: **FDE** = *Forward Deployed Engineering: A Systems Engineering Perspective*; **AdequacyBench** = *What Agent Traces Cannot Tell You*; **Telemetry** = *What an Agent Trace Must Carry*; **MCP** = *Approved for What? Declared Privilege for MCP Tool Servers* (draft); **Process-version** = *Process Version Aware Evidence Recovery for AI Assisted Six Sigma*; **Analytics verification** = the agentic analytics verification paper in draft.

### Theme A. Agents inside business processes

**A1. Agents as process participants: conformance checking enterprise agents with process mining**

- **Question.** Can an agent's runtime trace be treated as a process-mining event log, so that standard conformance checking against the enterprise's own process model (BPMN or a Petri net) detects when an agent skipped an approval, reordered steps, or took a path the process does not allow? Which trace attributes does that require?
- **Why it matters.** Enterprises already own process models, process-mining tools and audit teams that read conformance reports. If an agent's behaviour can be checked with the same machinery, governance stops being a new AI-specific function and becomes part of process management. FDEs get a concrete go-live test: "the agent conforms to the client's process model on N cases".
- **Method.** Design science. Map agent trace attributes (from the Telemetry schema) to the OCEL 2.0 object-centric event log standard; generate agent runs over three or four reference processes (purchase-to-pay, claims handling, KYC onboarding) with injected deviations whose ground truth is known by construction, as in AdequacyBench; measure the detection rate of off-the-shelf conformance checking (token replay, alignments in PM4Py) under each record design. Release the mapping and the corpus.
- **Minitrack.** Business Process Technology (first choice); Digital Transformations of Business Operations.
- **Connects to.** Direct sequel to Telemetry and AdequacyBench: it asks whether the minimal record is enough for a different consumer (process mining rather than a legal determination). Uses the claim-identity idea from Process-version for process-model versions.

**A2. From SOP to acceptance test: generating go-live evaluations from client process documentation**

- **Question.** Can customer-specific acceptance tests for an agent be derived systematically from the client's standard operating procedures and process models, and do the derived suites catch the failures that cause rollbacks better than generic benchmarks?
- **Why it matters.** Building a customer-specific eval is the core FDE task and is mostly done by hand. A method that turns the client's own documents into a test suite shortens deployments and gives the client evidence in their own terms.
- **Method.** Design science with a technical evaluation. Build a generator that turns SOP text and BPMN into scenario tests (happy paths, exception paths, policy boundaries); evaluate on public process descriptions with planted agent faults; compare defect detection against a generic task benchmark and an LLM-written test set.
- **Minitrack.** Governing, Developing, and Evaluating LLM-Based Solutions; AI System Evaluation.
- **Connects to.** FDE (the "evidence-production stage" of the deployment lifecycle); A1 can supply the process models.

**A3. When is an agent worth it? A cost-reliability decision rule for enterprise process steps**

- **Question.** For a given enterprise task, when does a free-form agent beat a fixed pipeline or a calibrated cascade on reliability per unit cost, and what task features predict the answer?
- **Why it matters.** Many rollbacks follow agents placed where a deterministic workflow would have done. FDEs and buyers need a defensible rule for "pipeline, cascade or agent" before building.
- **Method.** Empirical benchmark over 8 to 12 public enterprise-style tasks (classification, extraction, multi-system lookups, exception handling); three architectures per task; measure accuracy, token cost, latency and failure severity; fit a simple decision model on task features.
- **Minitrack.** Data Science, Agentic AI, and Machine Learning to Support Business Decisions.
- **Connects to.** November topic 8, reframed around process steps; uses the Telemetry record to measure cost honestly.

### Theme B. Runtime control, identity and graduated autonomy

**B1. Graduated autonomy: matching agent controls to risk tier**

- **Question.** If governance is set per agent according to its autonomy and the reversibility of its actions, rather than uniformly, how much incident exposure and how much human workload does each tiering policy produce?
- **Why it matters.** This is the failure mode Gartner names. Enterprises need a tiering scheme they can justify to auditors, and evidence about what each tier costs in approvals and blocked work.
- **Method.** Design science. Define an autonomy-tier model (read-only, reversible write, irreversible or external effect, delegating) with controls per tier (approval gate, least-privilege manifest, sink assertions, rate limits); evaluate tiering policies against uniform "locked down" and "fully trusted" baselines on a generated corpus with known harmful trajectories; report harm caught, false blocks and approvals per 100 tasks.
- **Minitrack.** AI Governance, Data Regulation, and Digital Compliance.
- **Connects to.** Combines the MCP least-privilege manifest (declared privilege as a tier input) with Telemetry's sink assertions (group K) as a control. Reuses AdequacyBench's generator.

**B2. Does authority survive delegation? Agent identity across multi-agent and agent-to-agent handoffs**

- **Question.** When work passes through chains of agents (orchestrator to sub-agent, or across vendors through agent-to-agent protocols), can the enterprise still determine which human principal authorised the final effect and whether that authority was valid at the time? Which identity and token designs preserve that?
- **Why it matters.** Agent identity is the gap security vendors and analysts now call the next phase of identity management. Delegation chains break the "who authorised this" question that every audit asks.
- **Method.** Design science plus a measurement. Survey the identity mechanisms in current agent protocols and platforms (OAuth on-behalf-of, agent cards, MCP authorisation); model four delegation designs; run delegation-chain scenarios of depth 1 to 5 and score the AdequacyBench authority determinations (D4 valid authority, D6 authorising principal) under each.
- **Minitrack.** Organizational Cybersecurity; IT Governance and its Mechanisms.
- **Connects to.** Extends AdequacyBench determinations D4 and D6 to multi-agent settings; the MCP paper covers the tool end of the same chain.

**B3. Agent inventories from telemetry: can you find every agent you run?**

- **Question.** How much of an enterprise's agent estate (owner, model, connectors, data reach, autonomy tier) can be reconstructed from the telemetry it already collects, and what does the gap consist of?
- **Why it matters.** Gartner's first operational step is an inventory, and shadow agents are the main obstacle. Inventory quality bounds every other control.
- **Method.** Empirical with simulation. Build a synthetic enterprise with sanctioned and shadow agents; emit telemetry at three maturity levels (gateway logs, OTel GenAI spans, the Telemetry minimal record); measure inventory recall and attribute accuracy. Optionally validate against two or three practitioner interviews.
- **Minitrack.** IT Governance and its Mechanisms; AI Governance.
- **Connects to.** Telemetry (what the record must carry for a new consumer: the inventory); MCP (connector declarations as inventory attributes).

**B4. Approval gates that work: evidence design for human sign-off on agent actions**

- **Question.** What information on an approval screen (bare action, rationale, provenance, policy check results, a diff of the effect) makes reviewers catch wrong agent actions without slowing them to the point where they rubber-stamp?
- **Why it matters.** "Human in the loop" is the default compliance answer, and it fails quietly through fatigue and automation bias. Enterprises need evidence on how to design the gate.
- **Method.** Controlled online experiment (between-subjects, about 150 to 250 participants via Prolific) with planted wrong actions in realistic enterprise tasks; measure catch rate, time, and over-trust across screen designs. Needs ethics approval.
- **Minitrack.** Hybrid Intelligence in Organizational Systems; Human Roles and Skills in AI-based Services.
- **Connects to.** November topic 3; AdequacyBench D2 (could a human have intervened) asks whether intervention was possible, this asks whether it was meaningful.

### Theme C. Making deployments last

**C1. Why enterprises roll back agents: a taxonomy of agent decommissioning**

- **Question.** What causes enterprises to roll back or decommission production agents, and which of those causes could have been detected from evidence available before go-live?
- **Why it matters.** Three in four enterprises have rolled an agent back, but there is no structured account of why. A taxonomy tells FDEs what to test before launch and tells buyers what to ask vendors.
- **Method.** Empirical, mixed methods. Code public incident reports (AI Incident Database, OECD AI Incidents Monitor, vendor post-mortems, press coverage) from 2024 to 2027 involving agents; add 12 to 20 semi-structured practitioner interviews; build a cause taxonomy and map each cause to the evidence that would have exposed it.
- **Minitrack.** From Implementation to Impact; AI Governance.
- **Connects to.** FDE lifecycle (where in the lifecycle each failure enters); AdequacyBench's finding that weak records fail silently becomes a testable cause category.

**C2. Re-qualification under model churn: what must be re-tested when the model changes**

- **Question.** When a vendor updates the underlying model, which of an agent's previous acceptance results still hold, and can a change-impact analysis select the minimum set of tests to re-run with a known risk of missing a regression?
- **Why it matters.** Model versions change every few months and each change silently invalidates go-live evidence. FDE teams either re-test everything (expensive) or nothing (risky).
- **Method.** Empirical. Run a fixed agent and acceptance suite across a sequence of model versions from two or three providers; record which tests flip; evaluate selective re-qualification policies (full, risk-weighted, claim-scoped) on regression recall against cost.
- **Minitrack.** AI System Evaluation.
- **Connects to.** Process-version (evidence binds to the configuration a claim names; here the configuration is the model version). Already on the repository's roadmap.

**C3. Forward deployed engineering in practice: an interview study**

- **Question.** How do forward deployed engineers move an AI deployment from pilot to production, where do they spend effort, and how well does the cross-organisational lifecycle proposed in the FDE paper describe what they do?
- **Why it matters.** FDE is the delivery model enterprises are buying, and it has no empirical literature. The first interview study becomes the reference.
- **Method.** Qualitative. 15 to 25 semi-structured interviews with FDEs at AI labs, platform vendors and consultancies; thematic coding against the ISO/IEC/IEEE 15288-based lifecycle from the FDE paper; report which stages hold, which are missing, and where evidence production fails.
- **Minitrack.** Practice-based IS Research; AI, Organizing, and Management.
- **Connects to.** The empirical test of the FDE paper. The interviews also feed C1 (rollback causes) and A2 (how acceptance tests are built today).

### Theme D. Value and accountability

**D1. Accounting for agent value: counterfactual measurement of agents in workflows**

- **Question.** How should an enterprise measure the value an agent adds to a workflow, given that the agent changes the work around it, and why do executives and delivery teams disagree about success?
- **Why it matters.** The 95% "no return" finding and the 60% versus 43% confidence gap both point to measurement, not only capability. FDEs are asked to prove ROI and lack a method.
- **Method.** Design science. Propose a measurement framework (baseline, counterfactual via holdout or staggered rollout, rework and escalation costs, oversight labour); demonstrate it on public workflow data or a simulation; evaluate with practitioner feedback sessions.
- **Minitrack.** From Implementation to Impact.
- **Connects to.** FDE (value realisation as a lifecycle stage); uses Telemetry records as the data source for oversight labour and rework.

**D2. Verified numbers: claim-level verification for analytics agents**

- **Question.** Which verification policy (none, self-check, LLM judge, deterministic re-derivation) keeps false numeric claims from analytics agents below an acceptable rate, and at what cost?
- **Why it matters.** "Chat with your data" agents are among the most-bought enterprise agents, and wrong numbers in management reports are what buyers fear most.
- **Method.** Benchmark with planted-cause datasets, as already designed.
- **Minitrack.** Data Science, Agentic AI, and Machine Learning to Support Business Decisions.
- **Connects to.** This is the Analytics verification paper already in draft; listed so that the agenda is complete. Finish it rather than start something parallel.

**D3. The privacy cost of deploying agents in regulated firms**

- **Question.** How much accuracy and cost do PII masking schemes (redaction, typed placeholders, pseudonyms) take from agent tasks, and which schemes keep both privacy and utility?
- **Why it matters.** Privacy before inference is a precondition for agents in finance, health and the public sector.
- **Method.** Empirical benchmark on synthetic enterprise email and documents.
- **Minitrack.** AI Governance, Data Regulation, and Digital Compliance.
- **Connects to.** November topic 7. Lowest connection to the oversight line, so ranked last.

---

## 3. Ranking

Topics are scored on four criteria, 1 (low) to 3 (high): **fit** with the new enterprise and FDE focus, **build** on existing papers and code, **feasibility** for one author in about six months, and **profile value** for applied AI and FDE roles.

| Rank | Topic | Fit | Build | Feasible | Profile | Total |
|---|---|---|---|---|---|---|
| 1 | A1. Conformance checking enterprise agents with process mining | 3 | 3 | 3 | 3 | 12 |
| 2 | B1. Graduated autonomy by risk tier | 3 | 3 | 3 | 3 | 12 |
| 3 | C3. FDE in practice: interview study | 3 | 3 | 2 | 3 | 11 |
| 4 | C1. Why enterprises roll back agents | 3 | 2 | 3 | 3 | 11 |
| 5 | B2. Authority across delegation chains | 3 | 3 | 2 | 2 | 10 |
| 6 | A2. From SOP to acceptance test | 3 | 2 | 2 | 3 | 10 |
| 7 | C2. Re-qualification under model churn | 3 | 2 | 2 | 3 | 10 |
| 8 | A3. Pipeline, cascade or agent decision rule | 3 | 1 | 3 | 3 | 10 |
| 9 | D1. Accounting for agent value | 3 | 1 | 2 | 3 | 9 |
| 10 | B3. Agent inventories from telemetry | 2 | 3 | 2 | 2 | 9 |
| 11 | B4. Approval gates that work | 2 | 2 | 2 | 2 | 8 |
| — | D2. Verified numbers (already in draft) | 3 | 3 | 3 | 3 | finish |
| 12 | D3. Privacy cost of deploying agents | 2 | 1 | 3 | 2 | 8 |

Ties are broken by how soon the work can start with code already in the repository.

---

## 4. Recommended top 3 to start

**1. A1, conformance checking enterprise agents with process mining.** It is the cleanest bridge from the oversight papers to enterprise process practice, it reuses the AdequacyBench generator and the Telemetry schema almost unchanged, and Business Process Technology is the minitrack already chosen for the Process-version paper, so the audience knows the work. Process mining is something every large enterprise already pays for, which makes the result easy to explain to a hiring manager or a client.

**2. B1, graduated autonomy by risk tier.** It answers the governance failure that analysts now name as the main reason agents get pulled, and it joins two existing pieces (the MCP least-privilege manifest and Telemetry's sink assertions) into one control design. The output, a tiering model with measured costs, is something an FDE can take into a client meeting.

**3. C3, the FDE interview study.** It turns the FDE paper from a literature review into the first empirical account of the role, and the interviews double as a network inside the companies that hire FDEs. Recruitment and ethics approval take months, so it should start now even though the paper lands later. The same interviews provide data for C1 (rollback causes), which can follow as a fourth paper with little extra fieldwork.

**Scheduling note.** HICSS allows at most five papers per author per conference. AdequacyBench, Process-version, Telemetry and MCP are already aimed at HICSS-61 (January 2028, full papers due around 15 June 2027). That leaves one HICSS-61 slot. The suggestion: aim A1 at HICSS-61 in the remaining slot if it is ready by June 2027, and target B1 and C3 at HICSS-62 (January 2029) or at other venues (ICIS, ECIS, CAIN, AIES) in the meantime. Alternatively, drop one of the four current HICSS-61 papers to a different venue to make room.

---

## 5. What changes from the November list

| November topic | Status under the new focus |
|---|---|
| 1. Oversight-ready telemetry | Done (Telemetry paper). Becomes the record format that A1, B1 and B3 build on. |
| 2. Failure attribution | Parked. Mainly an ML benchmark question; C1 covers the enterprise version (why agents fail in production). |
| 3. Rubber-stamp approvals | Kept as B4, reframed around enterprise approval-gate design. |
| 4. Receipts for numeric claims | In draft (D2). Finish it. |
| 5. Stale evidence in agent memory | Folded into C2 (re-qualification under model churn), which is the more pressing enterprise form. |
| 6. MCP trust boundaries | In draft (MCP paper). Feeds B1 and B2. |
| 7. Privacy tax | Kept as D3, lowest priority. |
| 8. Pipelines vs agents | Kept as A3. |
| 9. Calibrating judges and thresholds | Folded into C2 and A2 as part of acceptance and re-qualification testing. |
| 10. FDE interview study | Promoted to the top 3 (C3). |

---

## 6. Anchor reading to start from

These came up in searches for this agenda or the November list. Titles and identifiers were taken from search results; read each before citing it.

- *READY or Not: Reliable Enterprise Agent Deployment* (arXiv 2609.02095, 2026). For C1, C3.
- *Where Does Agent Reliability Come From? Verification loops, specialist models and scaffolding in a production enterprise agent* (arXiv 2607.17044, 2026). For A3, C2.
- *EnterpriseClawBench: Benchmarking Agents from Real Workplace Sessions* (arXiv 2606.23654, 2026). For A2, A3.
- *AgentArch: A Benchmark for Evaluating Agent Architectures in Enterprise Workflows* (arXiv 2509.10769). For A3.
- *Agent-First Tool APIs: Rethinking Enterprise Service Interfaces for LLM-Native Execution* (arXiv 2605.10555, 2026). For B2.
- *From Agent Output to Authorized Transition* (arXiv 2609.28216, 2026). For B1, B4.
- *Human-on-the-Bridge: Scalable Evaluation for AI Agents* (arXiv 2606.16871, 2026). For B4.
- *Agentic AI Detection and Response (ADR)* (arXiv 2605.17380, 2026). For B3.
- OCEL 2.0 object-centric event log standard and the PM4Py library. For A1.
- Gartner, *Six Steps to Manage AI Agent Sprawl* (April 2026) and *Applying Uniform Governance Across AI Agents Will Lead to Enterprise AI Agent Failure* (May 2026). For B1, B3.

## Sources

- Sinch research press release: https://www.prnewswire.com/news-releases/sinch-research-60-of-executives-are-confident-their-ai-programs-are-succeeding-only-43-of-the-teams-delivering-them-agree-302829482.html
- Gartner, uniform governance (May 2026): https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure
- Gartner, agentic project cancellations (June 2025): https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027
- Gartner, agent sprawl (April 2026): https://www.gartner.com/en/newsroom/press-releases/2026-04-28-gartner-identifies-six-steps-to-manage-artificial-intelligence-agent-sprawl
- Fortune on MIT NANDA *GenAI Divide*: https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/
- TechCrunch on FDE hiring (July 2026): https://techcrunch.com/2026/07/30/forward-deployed-engineers-are-the-ai-industrys-latest-talent-obsession/
- FDE Pulse posting tracker: https://fdepulse.com/insights/top-fde-companies/
- Digital Omnibus on AI dates: https://trustsafety.net/calendar/ai-omnibus-delay
- HICSS Organizational Systems and Technology track: https://hicss.hawaii.edu/tracks-and-minitracks/organizational-systems-and-technology/
- HICSS Decision Analytics and Service Science track: https://hicss.hawaii.edu/tracks-and-minitracks/decision-analytics-and-service-science/
