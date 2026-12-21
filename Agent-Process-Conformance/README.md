# Agent process conformance

Code and results for "Log Construction and Conformance Blind Spots: Alignment-Based Checking of LLM Agent Traces Against Enterprise Process Models" (HICSS-61 draft).

DOI: [10.5281/zenodo.25501088](https://doi.org/10.5281/zenodo.25501088)

## What this measures

Can process-mining conformance checking see what an enterprise AI agent did
against the client's own process model? The benchmark generates agent-executed
cases of purchase-to-pay, insurance claims and customer onboarding, half with
one of seven planted deviations (D1 skipped approval, D2 reordering,
D3 unsanctioned activity, D4 duplicate effect, D5 wrong approver, D6 wrong
binding, D7 stale model version), and evaluates:

- three ways of building an event log from OpenTelemetry GenAI spans
  (session as case, case ids parsed from tool arguments, case read from the
  new process group P, with an OCEL 2.0 export when group O is present);
- three PM4Py checkers (token-based replay, alignments, Declare);
- all 64 combinations of six attribute groups (P, R, C, F, B, K), in a
  checkable mode and an assertion mode.

## Headline results (18,000 cases, 5 seeds)

| Design | Detects | False alarms | Bytes above OTel |
|---|---|---|---|
| Session as case (OTel) | everything, uselessly | 98.5% | 0% |
| Parsed case id (OTel) | D5/D6/D7 at ~38% | 38.9% | 0% |
| P + F, alignments | D1-D4, D7 at 100%; D5, D6 at 0% (all fitness 1) | 0% | 22.8% |
| P R C F B (minimal checkable) | all classes 100% | 0% | 32.5% |
| P F K (runtime asserts) | all classes 100% | 0% | 26.6% |

Token replay and Declare (PM4Py defaults) detect 0% of D3. Parsed ids put 79.8%
of approvals in the right case. V, M and H add 65.5% and are read by no check.

## Reproduce

    pip install -r requirements.txt
    python3 -m apc.run          # ~1.5 min on 4 cores, writes results/results.json and results/ocel/*.jsonocel
    python3 -m apc.report       # writes results/summary.json
    python3 figure.py           # fig1.png, fig2.png
    node paper.js --named       # manuscript with author details (needs the docx npm package)
    node paper.js               # anonymous copy for double-blind submission

Everything is deterministic. PM4Py is AGPL-3.0; this code only imports it.
The committed OCEL 2.0 logs are gzipped (`results/ocel/*.jsonocel.gz`); `gunzip` them
before `pm4py.read_ocel2_json`. A fresh run writes them uncompressed.

## Layout

    apc/processes.py   three reference processes, v1 and v2 models
    apc/generate.py    agents, sessions, deviations and decoys; ground truth
    apc/record.py      attribute groups, record projection, byte ledger
    apc/extract.py     session / parsed / object-centric logs; OCEL 2.0 export
    apc/check.py       token replay, alignments, Declare; evidence checks
    apc/run.py         all experiments
    apc/report.py      pooled rates, Wilson intervals, Shapley values, minimal sets
