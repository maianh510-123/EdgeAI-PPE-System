# Workspace folders and Git policy

`ce_project` is the single Git working tree. Our normal working branch is **khue**.
Use this layout for new work. Existing received packages and measured run contents
stay intact; historical paths and compatibility links are retained.

## Main folders

| Folder | Put here | Git policy for new files |
|---|---|---|
| `src/` | Application and reusable inference code | Track |
| `scripts/` | Executable training, export, evaluation and maintenance tools | Track |
| `tests/` | Tests and small intentional fixtures | Track |
| `configs/` | Reusable run/application settings and class mappings | Track; no credentials |
| `docs/` | Instructions, reports, LaTeX, references, receipts, daily activity logs | Track; live agent message/status files are local |
| `team_exchange/incoming/<sender>/<package>/` | Original packages received from friends | Local, ignored; source links/hashes and reviews go in `docs/teammates/` |
| `team_exchange/outgoing/<recipient>/<package>/` | Finished, selected handoffs you intend to share | Track code, README, metadata and selected sample outputs; binaries/archives follow rules below |
| `datasets/<dataset>/` | Working images, videos and labels | Payloads local; README, YAML, licenses and JSON manifests eligible for Git |
| `models/<model>/` | Working checkpoints and exports | Binaries local; README, active manifest and export sidecars eligible for Git |
| `experiments/<phase>/<run>/` | Raw measurements and generated run outputs | Track summaries, CSV metrics, protocols and manifests; raw JSONL/media/log streams local |
| `archive/` | Retired local material | Local, ignored except its README |

`README.md`, `AGENTS.md`, `.gitignore`, dependency files, `pyproject.toml`, `main.py`
and `.git/` remain at the root. `.git/` is Git's metadata, never a package folder.

## Received packages

```text
team_exchange/incoming/
  README.md
  quoc_hao/
    week6_5class_full_20261105/       existing original
    hao_week7_9_20261112/            existing original
  <sender>/
    2026-11-12_<topic>_v1/           example for a future receipt
```

1. Save a received folder/archive under the sender's name. Preserve original
   names, manifests, labels and READMEs inside the package.
2. Record the date, source/download link, file hashes and validation in a receipt
   under `docs/teammates/`; link it from `docs/TEAM_EXCHANGE.md`.
3. Read package inputs directly when appropriate. Make an intentional working
   copy under `datasets/` or `models/` when you need to change them.
4. Change project code in `src/` or `scripts/`, rather than editing received originals.

The incoming payload is not copied into Git just because a task finishes. Another
machine needs the original package from the recorded source. Ignoring local files
does not delete them or prevent agents reading them in this shared workspace.

## Outgoing handoffs

```text
team_exchange/outgoing/
  README.md
  mai_anh/
    handoff_to_maianh/              existing supported integration handoff
    2026-11-12_<topic>_v1/           example for a future handoff
  <recipient>/
    YYYY-MM-DD_<topic>_v1/
```

Build a new dated/versioned package instead of overwriting a previously sent one.
Include a README or PACKAGE.md explaining contents, class names, commands, versions,
checkpoint/input hashes, actual checks performed and any pending decisions. Use
[the package template](templates/TEAM_PACKAGE.md). Include only what the recipient
needs: source, small configurations, summary reports and selected sample JSONL.

Compressed bundles and new model binaries are ignored by default. For a new binary
handoff, put its download location and SHA-256 in the package README, or deliberately
review and whitelist the exact artifact. The six model files already approved in
Mai Anh's existing handoff are explicitly included by `.gitignore`; their shipped
model files will not be lost when the canonical handoff is staged. New binaries
under other outgoing paths do not inherit that exception.

A prepared folder or a pushed commit does not prove a person received the package.
Record delivery/acknowledgement only when it actually happens.

## Experiments and reports

Use `experiments/week7_9/2026-11-12_<task>_<run-id>/` for a new run, and preserve
completed and interrupted run directories. Capture commands, versions, model/input
hashes, thresholds and completion status. A summary/verification record identifies
whether a run completed. Never silently replace raw evidence to improve a report.

Keep the written result, plots selected for the report and LaTeX under
`docs/benchmarks/<run>/` or `docs/reports/`. Raw frame/prediction JSONL, media,
training trees and stdout logs stay local. Selected integration samples belong in
an outgoing handoff, where `.jsonl` files are eligible for Git.

## Existing legacy paths

`handoff_to_maianh`, `references`, `reports` and `logs` are compatibility symlinks.
Use their canonical targets under `team_exchange/` and `docs/` for new work.
`data/` is the old synthetic-app placeholder; new real inputs go in `datasets/`.
`communication_testbed/` supports the existing communication tools and stays in
place. `ppe-research/` and root `week6_5class_full_20261105/` are historical trees
with paths already referenced by scripts/history; this policy does not move them.
The unused root `code/` folder contained only a Finder metadata file and was moved
to `archive/legacy/code/`. Active code belongs in `src/` or `scripts/`.

## Finish and push on khue

Before editing shared paths, check the agent mailbox/status. Before any commit or
push, confirm the branch:

```sh
git branch --show-current          # expected: khue
git status --short
git add <finished-files-or-folders>
git diff --cached --stat
git diff --cached --check
git commit -m "Describe the completed work"
git push origin khue
```

Use `git add -A` only after reviewing that every included modification, rename and
deletion is intentional. In particular, the earlier Git-root migration includes
compatibility-link/canonical-package path changes that should be reviewed together.
Stage code, documents and selected outcomes; keep incomplete work separate.
The user pushes completed work unless explicitly asking an agent to do so.

To merge teammates' main-branch changes into khue, preserve current work first,
then `git fetch origin` and `git merge origin/main`. A merge from main does not
require switching your normal working branch to main. Do not reset, force-push or
rewrite shared history as routine cleanup.

## Already tracked artifacts

`.gitignore` controls new files. It does not untrack existing committed datasets,
models or output images. This change does not run `git rm --cached`, delete raw
packages or rewrite history. Any future removal of already tracked artifacts
requires a reviewed change that preserves the local files and a reliable source.

Validation: [ignore-rule/link checks](workspace/folder_policy_verification_20261112.json) and [existing tracked local-artifact inventory](workspace/tracked_local_artifacts_20261112.json). The inventory found 3,193 previously tracked paths matching local-only rules; the six old handoff model paths remain eligible at their canonical outgoing destinations through the exact whitelist. No index cleanup was performed.
