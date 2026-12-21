# Paper knowledge graph

A living map of how the PAISE papers connect: the questions they ask, the concepts they share, the methods and artifacts they use, and how each paper builds on the ones before it.

![PAISE research knowledge graph](knowledge-graph.svg)

- **[knowledge-graph.html](knowledge-graph.html)**: interactive map (rendered with [Archify](https://github.com/tt-a1i/archify)). Click a node and choose Explain for its summary and the papers that touch it.
- **[GRAPH.md](GRAPH.md)**: generated tables: paper lineage (Mermaid), the full paper × concept matrix, and per-paper findings, methods, artifacts and foundations.
- **[graph.json](graph.json)**: the source of truth. Everything else is generated from it.

## How to read it

The papers form one programme around a single gap that Paper 1 names: organisations hold AI capability they cannot put into production because nothing produces verification evidence that their processes will accept.

- **P1 (FDE)** frames deployment as a cross-organisational systems-engineering problem and locates the *capability-deployment verification gap* at the evidence-production stage of the lifecycle.
- **P2 (agent-trace adequacy)** builds the first instrument for one part of that gap: can a runtime record actually answer an oversight question? It introduces AdequacyBench and finds that the *relation* (derivation, authority, binding), not the typing, is what weak records lack, and that they fail *silently*.
- **P3 (process-version evidence)** carries the same concern into AI-assisted Six Sigma: evidence is only admissible for the *claim identity* (process and observation version) it was collected under.
- **P5 (oversight-ready telemetry)** ablates the P2 record to the minimal attribute set (six groups, +7.6% bytes) and separates *asserted* from *checkable* evidence.
- **P6 (agent process conformance)** turns the same question toward the enterprise's own process model: can process-mining conformance checking see what an agent did? Plain spans give no usable case notion, and with one, control-flow checking passes every wrong approver and wrong binding as conformant (*silent unsoundness* again). The minimal record adds a case id and model version to P5's evidence groups (+32.5% bytes).

Paper ids follow the programme numbering (P6 is the agent process conformance paper); P4 (verification adequacy in agentic analytics) is still in draft and joins the graph when written. The map draws each paper's primary concepts only. The full matrix, including secondary concepts such as ground truth by construction, is in [GRAPH.md](GRAPH.md).

## Adding a new paper

Do this in the same pull request that adds the paper to the repository.

1. **Add the paper to `graph.json`.** Add a `paper` node (`id` such as `P7`, `short`, `label`, `status`, `doi`, `path`, `kind`, `question`, `summary`). Then add its edges:
   - `addresses` edges to concepts. Reuse existing concept ids wherever the paper touches them, and add a new `concept` node only for an idea that is genuinely new. Mark the paper's one to three central concepts with `"primary": true`; only those are drawn on the map.
   - `builds_on` (reuses an earlier paper's corpus, code or framing) or `continues_theme` (takes up a problem an earlier paper named) edges to earlier papers, each with a short `label` and an `evidence` pointer to the sections that show it.
   - `reports` edges to two or three `finding` nodes, plus `supports` edges from findings to the concepts they evidence.
   - `uses_method`, `produces` / `uses_artifact` and `grounded_in` edges, reusing existing method, artifact and foundation nodes where they apply.
2. **Unpublished or under double-blind review?** Put the nodes and edges in `graph.private.json` instead. It is gitignored and merged only into the private view, so nothing about the paper reaches GitHub. When the paper goes public, move its entries into `graph.json` and its positions into `archify/layout.json`.
3. **Place it on the map (optional).** Add positions for the new paper and any new concept or artifact to `archify/layout.json` (or `layout.private.json`). If you skip this, the build warns and Archify lays the map out automatically.
4. **Validate and render.** Run `knowledge-graph/render.sh` (and `knowledge-graph/render.sh --private` for the full private view in `knowledge-graph/private/`). `build.py` refuses a graph with unknown node ids, orphans, or a paper without concepts or findings. Archify's `finalize` must pass all four gates.
5. **Update the narrative.** Add a bullet for the paper under "How to read it" above, and commit `graph.json`, `GRAPH.md`, `archify/`, `knowledge-graph.html` and `knowledge-graph.svg`.

Requirements: Python 3, Node, and the Archify skill installed at `~/.claude/skills/archify` (override with `ARCHIFY=/path/to/archify`).
