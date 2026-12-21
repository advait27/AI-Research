# Oversight-Ready Telemetry

Code and results for the paper "What an Agent Trace Must Carry: Minimal
Oversight-Ready Telemetry for Agentic AI" (HICSS-61 draft).

DOI: [10.5281/zenodo.25154966](https://doi.org/10.5281/zenodo.25154966)

## What this measures

AdequacyBench (`../AdequacyBenchartifact/`) showed that OpenTelemetry GenAI
spans answer 16.3% of six oversight determinations and a label-propagating
substrate answers 100%. This study asks which attributes of that substrate do
the work, and what they cost. The record is split into eleven attribute groups
and all 2,048 combinations are evaluated on the same 1,200 trajectories, in two
modes: `any` (the runtime may assert conclusions) and `checkable` (answers must
be recomputable from source typings and recorded relations).

| Group | Meaning | Origin |
|---|---|---|
| V | policy and authorisation verdicts | governance layer |
| R | approval reviewer typing | governance layer |
| S | source and payload typing | governance layer |
| M | compliance and context metadata | governance layer |
| H | hash chain | governance layer |
| L | value labels | substrate |
| E | derivation edges | substrate |
| C | capability state | substrate |
| F | effect signature | substrate |
| B | authorisation binding | substrate |
| K | sink assertions | new |

## Headline results

| Design | Groups | Joint rate | Bytes / trajectory | Above OTel |
|---|---|---|---|---|
| OTEL | none | 0.163 | 8,807 | 0.0% |
| GUARD | VRSMH | 0.288 | 14,202 | 61.3% |
| TYPED | VRSMHLECFB | 1.000 | 14,891 | 69.1% |
| MIN-CHECK | RSECFB | 1.000 | 9,478 | 7.6% |
| MIN-ASSERT | FK | 1.000 | 8,956 | 1.7% |

V, M and H never change any of the six determinations but are 96% of the bytes the governance
layer adds. Under span loss every design without loss detection gives wrong
answers; with the hash chain (H) a resolver withholds absence-based
conclusions and gives none, at a cost in coverage. The chain alone cannot see tail truncation (loss after the
last surviving span); a terminal commitment (span count and last hash, emitted
when the session closes) closes that gap for 71 bytes per trajectory. See
`tail_truncation` in `results/results.json`.

## Reproduce

    pip install scipy matplotlib        # AdequacyBench needs scipy
    python3 -m ortel.run                # writes results/results.json (~20 s)
    python3 figure.py                   # writes fig1.png, fig2.png
    node paper.js && node paper.js --named   # writes the manuscripts (needs docx)

Run from this folder. `ortel` imports the corpus generator and domain model
from `../AdequacyBenchartifact/` unchanged, so both papers share one source of
truth. Everything is deterministic.

## Layout

    ortel/schema.py    attribute groups, superset record, exact byte ledger
    ortel/resolve.py   attribute-driven resolvers, both modes, gap detection
    ortel/run.py       factorial, Shapley values, minimal sets, loss, seeds
    results/results.json   every number in the paper
    figure.py          Figures 1 and 2
    paper.js           manuscript generator

## Checks built into the run

- On the three designs shared with AdequacyBench (OTEL, GUARD, TYPED), coverage
  and soundness match AdequacyBench for every determination
  (`reproduction` in results.json).
- The factorial projects each design onto the groups a resolver can read; 43
  designs are re-resolved on full records to confirm the projection
  (`projection_check`, 0 mismatches).
- Serialised sizes are exactly additive by group and are confirmed by direct
  serialisation for every named design.
