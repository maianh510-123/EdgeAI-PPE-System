# EdgeAI PPE workspace

Work directly in **ce_project**, on branch **khue**. The remote repository remains
`maianh510-123/EdgeAI-PPE-System`.

Start with [folder and Git policy](docs/WORKSPACE_LAYOUT.md) and
[project instructions and results](docs/README.md).

```text
ce_project/
  src/                 application and reusable inference code
  scripts/             executable training/export/test/benchmark tools
  tests/               tests and small intentional fixtures
  configs/             reusable settings and class mappings
  docs/                instructions, reports, references, receipts, work logs
  team_exchange/
    incoming/<sender>/<package>/      original received packages (local)
    outgoing/<recipient>/<package>/   selected finished handoffs
  datasets/            working data; payloads local, metadata shareable
  models/              working weights local; manifests/sidecars shareable
  experiments/         runs; summaries/metrics shareable, raw streams local
  archive/             retired local material
```

- Received packages: [incoming guide](team_exchange/incoming/README.md).
- Prepared handoffs: [outgoing guide](team_exchange/outgoing/README.md).
- Current packages and sources: [exchange register](docs/TEAM_EXCHANGE.md).
- Agent coordination: [mailbox protocol](docs/agents/README.md).

The active models have five classes: `helmet`, `no_helmet`, `person`, `vest`,
`no_vest`. Working source data can have a different mapping; read its actual YAML
and labels before evaluating it. Existing compatibility links and historical
folders are explained in the layout guide; put new work in the canonical folders.

## Finish work and push

```sh
git branch --show-current       # expected: khue
git status --short
git add <finished-files-or-folders>
git diff --cached --stat
git diff --cached --check
git commit -m "Describe the completed work"
git push origin khue
```

The user pushes completed work unless explicitly asking an agent to do so.
Review all changes before staging. Keep incoming payloads, environments, caches,
working binaries and recovery files local. Existing committed large files remain
tracked until a separate reviewed cleanup; `.gitignore` does not untrack them.

For teammate updates, preserve local work, then `git fetch origin` and
`git merge origin/main` while on khue. No nested checkout or manual copying is needed.

## Checks and results

- [Week 6 inference tests](docs/benchmarks/WEEK6_RERUN.md)
- [Weeks 7–9 controlled benchmarks](docs/benchmarks/README.md)
- [Paired ONNX recall](docs/benchmarks/ONNX_RECALL.md)
- [Report handoff](docs/benchmarks/CHATGPT_REPORT_HANDOFF.md)
- [Git migration and rollback](docs/workspace/GIT_MIGRATION.md)

Synthetic application smoke check: `python3 -m unittest tests.test_smoke -v`.
