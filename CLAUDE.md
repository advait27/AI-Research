# Notes for Claude in this repository

## Every new paper updates the knowledge graph

`knowledge-graph/` holds a knowledge graph of all papers in this repository, rendered with the Archify skill. Whenever a paper is added (or a paper's status, DOI or findings change), update the graph in the same change by following "Adding a new paper" in `knowledge-graph/README.md`:

1. Add the paper node and its edges to `knowledge-graph/graph.json`, reusing existing concept, method, artifact and foundation ids. Papers under double-blind review go in the gitignored `knowledge-graph/graph.private.json` instead.
2. Optionally place new nodes in `knowledge-graph/archify/layout.json`.
3. Run `knowledge-graph/render.sh` (and `--private` for the full view) and make sure Archify `finalize` passes.
4. Add the paper to the narrative in `knowledge-graph/README.md` and commit the regenerated files.

Never commit `graph.private.json`, `layout.private.json` or `knowledge-graph/private/`.
