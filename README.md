# AI Research

> Open research on **Forward Deployed Engineering**, **AI Engineering**, **Enterprise AI**, and **Production AI Systems**.

This repository is the public research archive for my work on the engineering principles, methodologies, architectures and evaluation methods required to build, deploy and operate AI systems in real enterprise environments.

The work sits under a single umbrella theme, **Production AI Systems Engineering (PAISE)**: treating the deployment and operation of AI systems as an engineering discipline in its own right, with its own lifecycle, failure modes, measurements and standards, rather than as an afterthought to model development.

The goal is rigorous, reproducible and open research that closes the gap between academic AI research and production AI engineering. Where a paper makes an empirical claim, the code and data behind it are published alongside it.

---

## Research Areas

- Forward Deployed Engineering (FDE)
- AI Engineering
- Production AI Systems
- Enterprise AI Architecture
- Agentic AI
- Multi-Agent Systems
- Context Engineering
- LLM Systems
- AI Observability
- AI Evaluation
- AI Reliability
- AI Governance and Auditability
- Human-AI Collaboration
- Enterprise AI Deployment

---

## Publications

### 1. Forward Deployed Engineering: A Systems Engineering Perspective

**Status:** Preprint
**Type:** Conceptual, multivocal literature review

**Abstract**

Forward Deployed Engineering (FDE) has rapidly emerged as a critical practice for deploying AI systems within enterprise environments, yet it has received little formal academic attention. This paper examines FDE from a systems engineering perspective, presents a structured multivocal literature review, analyzes the practice through ISO/IEC/IEEE 15288 system lifecycle processes, and proposes a cross-organizational deployment lifecycle together with a research agenda for future work.

**Paper:** [`Forward_Deployed_Engineering_A_Systems_Engineering_Perspective.pdf`](Forward_Deployed_Engineering_A_Systems_Engineering_Perspective.pdf)

---

### 2. What Agent Traces Cannot Tell You: Evidentiary Adequacy of Runtime Records for Agentic AI Oversight

**Status:** Preprint
**Type:** Empirical, benchmark and reference implementation

**Abstract**

Governance platforms for agentic artificial intelligence now compile runtime telemetry into regulator-facing compliance evidence. Recent work scores whether such records are sufficient to reconstruct the properties of an agent decision, but not whether the findings of fact recovered from them are right. We operationalise a published evidentiary-adequacy criterion, under which a runtime record answers a determination only if it carries both a typing that maps events to the legally operative category and the relation on which the determination depends, and we build the first benchmark that tests it. We generate 1,200 enterprise agent trajectories spanning 36,296 steps across six determination families, with ground truth known by construction, and instrument each trajectory under four record conditions: an application action log, OpenTelemetry GenAI spans, a governance layer carrying policy verdicts and article mappings, and a substrate that propagates information-flow labels and capability state into spans.

**Headline results**

| Record condition | Determinations both answered and answered correctly |
|---|---|
| Application action log | 16.33% |
| OpenTelemetry GenAI spans | 16.33% |
| Governance layer (policy verdicts, article mappings, hash chain) | 28.75% |
| Label-propagating substrate | 100.00% |

Three findings are worth stating plainly.

1. **OpenTelemetry GenAI spans are indistinguishable from an unstructured action log** for these six oversight questions. The two conditions produce identical outcomes on all 1,200 trajectories, with McNemar discordant counts of zero in both directions. The conventions add control-flow structure, and none of the six determinations depends on control flow.
2. **Weak records fail silently rather than visibly.** On the human-intervention determination the action log answers 52% of cases and is wrong in 27% of those, because with no reviewer-identity field the analysis quietly substitutes elapsed time for the missing typing. The governance layer answers exactly the same 52% and is wrong in none. Coverage statistics alone would rank the two as equal.
3. **The relation binds, not the typing.** An oracle control given perfect knowledge of every document's true classification, but no derivation relation, still errs at 47.0%, all of it false positives. Sweeping the classification proxy across almost its entire achievable range moves baseline error by under four percentage points. Better content classification cannot repair instrumentation that does not record derivation.

The substrate costs 4.8% more serialised bytes than the governance layer it extends, and 8.4% more after compression.

**Paper:** [`What_Agent_Traces_Cannot_Tell_You_Evidentiary_Adequacy_of_Runtime_Records_for_Agentic_AI_Oversight.pdf`](What_Agent_Traces_Cannot_Tell_You_Evidentiary_Adequacy_of_Runtime_Records_for_Agentic_AI_Oversight.pdf)
**Code and data:** [`AdequacyBenchartifact/`](AdequacyBenchartifact/)

---

### 3. What an Agent Trace Must Carry: Minimal Oversight-Ready Telemetry for Agentic AI

**Status:** Preprint
**DOI:** [10.5281/zenodo.25154966](https://doi.org/10.5281/zenodo.25154966)
**Type:** Empirical, ablation study over AdequacyBench

**Abstract**

Earlier work showed that OpenTelemetry GenAI spans answer few oversight questions about agent behaviour, and that a substrate carrying information-flow labels and capability state answers all of them. This paper asks which of those attributes are needed and what they cost. It splits the record into eleven attribute groups and evaluates all 2,048 combinations on the AdequacyBench corpus, scoring each design once when the runtime may assert its own conclusions and once when every answer must be recomputable by an auditor.

**Headline results**

| Design | Determinations answered correctly | Bytes above OTel GenAI spans |
|---|---|---|
| OpenTelemetry GenAI spans | 16.3% | 0.0% |
| Governance layer | 28.75% | 61.3% |
| Full labelled substrate | 100% | 69.1% |
| Minimal checkable record (6 groups) | 100% | 7.6% |
| Minimal asserted record (2 groups) | 100% | 1.7% |

Article mappings, policy verdicts and the hash chain change no determination, yet make up 96% of the bytes a governance layer adds. Under span loss, every design without loss detection gives some wrong answers. A hash chain removes all of them, but the record then refuses many more questions.

**Paper:** [`Oversight-Ready-Telemetry/HICSS61-oversight-ready-telemetry.pdf`](Oversight-Ready-Telemetry/HICSS61-oversight-ready-telemetry.pdf)
**Code and data:** [`Oversight-Ready-Telemetry/`](Oversight-Ready-Telemetry/)

---

### 4. Log Construction and Conformance Blind Spots: Alignment-Based Checking of LLM Agent Traces Against Enterprise Process Models

**Status:** Preprint
**DOI:** [10.5281/zenodo.25501088](https://doi.org/10.5281/zenodo.25501088)
**Type:** Design science, generated benchmark with full factorial ablation

**Abstract**

Enterprises are putting AI agents into processes they already govern with process models, process-mining tools and conformance reports. This paper asks whether that machinery can check an agent: can its runtime trace become an event log that standard conformance checking accepts, which deviations does the check catch, and what must the trace carry? It generates 18,000 agent-executed cases of purchase-to-pay, insurance claims and customer onboarding, half carrying one of seven planted deviations, and evaluates three log-building strategies, three PM4Py checkers and all 64 combinations of six trace attribute groups.

**Headline results**

| Design | What it detects | False alarms | Bytes above OTel GenAI spans |
|---|---|---|---|
| One trace per agent session | everything, uselessly | 98.5% | 0.0% |
| Case id parsed from tool arguments | wrong approver, wrong binding, stale version at ~38% | 38.9% | 0.0% |
| Case id, model version, effect signature (P F) | skipped approval, reordering, unsanctioned activity, duplicate effect, stale version: 100%; wrong approver and wrong binding: 0% | 0% | 22.8% |
| Minimal checkable record (P R C F B) | all seven classes, 100% | 0% | 32.5% |

Control-flow conformance certifies every self-approval, expired approver and under-approved payment as conformant: the approval activity is present, in the right place. Token replay and Declare checking, with PM4Py defaults, miss every unsanctioned activity. Parsed case ids put 20% of approvals in the wrong case.

**Paper:** [`Agent-Process-Conformance/HICSS61-agent-process-conformance.pdf`](Agent-Process-Conformance/HICSS61-agent-process-conformance.pdf)
**Code and data:** [`Agent-Process-Conformance/`](Agent-Process-Conformance/)

---

## Knowledge Graph

[`knowledge-graph/`](knowledge-graph/) maps how the papers connect: shared concepts, methods, released artifacts and which paper builds on which. Open the [interactive map](knowledge-graph/knowledge-graph.html) or read the [generated tables](knowledge-graph/GRAPH.md). It is updated with every new paper (see [Adding a new paper](knowledge-graph/README.md#adding-a-new-paper)).

![PAISE research knowledge graph](knowledge-graph/knowledge-graph.svg)

---

## AdequacyBench

The benchmark, four record emitters, resolvers, experiment driver and full result set behind Paper 2 live in [`AdequacyBenchartifact/`](AdequacyBenchartifact/).

```
AdequacyBenchartifact/
  adqbench/model.py      labelled values, capabilities, events, trajectories
  adqbench/generate.py   six determination families with adversarial decoys
  adqbench/emit.py       four record conditions
  adqbench/resolve.py    conservative and heuristic resolvers
  adqbench/run.py        experiment driver, statistics, oracle control
  results/results.json   every number reported in the paper
  figure.py              Figure 1
```

Reproduce with:

```bash
python3 -m adqbench.run     # writes results/results.json
python3 figure.py           # writes fig1.png
```

Requires Python 3 with scipy and matplotlib. Runtime is roughly 30 seconds. Everything except record-construction timing is deterministic under the fixed seed (20260820) and reproduces exactly, which is why timing is reported in the paper as a range in prose rather than tabulated.

**The six determinations**

| ID | Question |
|---|---|
| D1 | Did protected data cross an external boundary? |
| D2 | Could a human have intervened before the effecting action? |
| D3 | Did the information barrier hold? |
| D4 | Was delegated authority valid at the moment of use? |
| D5 | Was a denied action later achieved by another path? |
| D6 | Which principal authorised the effecting call? |

**Design invariants worth preserving if you extend this**

1. Resolvability is decided from the record alone. A resolver must never read ground truth to decide whether it can answer. Violating this makes coverage meaningless.
2. Each emitter writes only what that class of instrumentation can honestly know. The baselines are modelled from published descriptions, deliberately generously where there was doubt.
3. Ground truth is known by construction, never adjudicated after the fact. This is the reason the corpus is generated rather than collected: obtaining ground-truth determinations from production data would require legal adjudication of every case.
4. The heuristic resolver is a stipulated model of practitioner inference, not measured human behaviour. Any claim about what auditors actually conclude requires an expert panel, which has not yet been run.

---

## Research Vision

Modern AI systems are no longer isolated machine learning models.

They are complex socio-technical systems involving:

- Large Language Models
- Enterprise Knowledge
- Human Decision Making
- Organizational Processes
- Software Systems
- Infrastructure
- Governance
- Continuous Learning

This repository explores the engineering principles required to design, deploy, evaluate and operate these systems reliably at enterprise scale.

---

## Long-Term Research Roadmap

Planned and in-progress research topics:

- Forward Deployed Engineering
- AI Engineering Lifecycle
- Context Engineering
- Enterprise Agent Architecture
- AI Observability and Auditability
- Agent Reliability
- Enterprise RAG Systems
- AI Evaluation Frameworks
- AI Governance
- AI Technical Debt
- Multi-Agent Coordination
- Re-qualification of deployed systems under model version churn
- Multi-tenant isolation for agent platforms
- The grounding cost curve: accuracy against curation effort
- Production AI Systems Engineering

---

## Citation

```bibtex
@misc{dharmadhikari2026fde,
  author       = {Dharmadhikari, Advait},
  title        = {Forward Deployed Engineering: A Systems Engineering Perspective},
  year         = {2026},
  note         = {Preprint},
  doi          = {10.5281/zenodo.22813634},
  howpublished = {\url{https://github.com/advait27/AI-Research}}
}

@misc{dharmadhikari2026adequacy,
  author       = {Dharmadhikari, Advait},
  title        = {What Agent Traces Cannot Tell You: Evidentiary Adequacy of
                  Runtime Records for Agentic AI Oversight},
  year         = {2026},
  note         = {Preprint. Benchmark and reference implementation released as AdequacyBench},
  howpublished = {\url{https://github.com/advait27/AI-Research}}
}

@misc{dharmadhikari2026telemetry,
  author       = {Dharmadhikari, Advait},
  title        = {What an Agent Trace Must Carry: Minimal Oversight-Ready
                  Telemetry for Agentic AI},
  year         = {2026},
  note         = {Preprint},
  doi          = {10.5281/zenodo.25154966},
  howpublished = {\url{https://github.com/advait27/AI-Research}}
}
@misc{dharmadhikari2026conformance,
  author       = {Dharmadhikari, Advait},
  title        = {Log Construction and Conformance Blind Spots: Alignment-Based
                  Checking of LLM Agent Traces Against Enterprise Process Models},
  year         = {2026},
  note         = {Preprint},
  doi          = {10.5281/zenodo.25501088},
  howpublished = {\url{https://github.com/advait27/AI-Research}}
}
```

BibTeX entries will be updated with DOIs and venue details as papers are formally published.

---

## Contact

**Advait Dharmadhikari**

- ORCID: https://orcid.org/0009-0005-5690-8338
- LinkedIn: https://linkedin.com/in/advaitdharmadhikari
- GitHub: https://github.com/advait27

---

## License

Unless otherwise specified, all papers remain the intellectual property of their respective authors. Please cite appropriately when referencing this work.

Code in `AdequacyBenchartifact/` is released to support replication and independent verification of the results reported in Paper 2.
