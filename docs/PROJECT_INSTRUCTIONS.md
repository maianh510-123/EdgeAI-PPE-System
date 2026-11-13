# Project working instructions

## Work history

- Record work performed in this workspace in `docs/logs/YYYY-MM-DD.log`, using the date in `Asia/Ho_Chi_Minh`.
- Read the latest relevant log entries before continuing earlier work. Verify the current files before relying on historical paths or results, particularly during directory reorganization.
- Append a timestamped entry at the end of each work session/turn that performs project work, including material source reviews. Preserve existing entries; do not overwrite history.
- Include the user's request, actions actually performed, affected paths, important commands/settings, validation results, and any pending inputs or blockers. Distinguish measured results, imported evidence, and unverified assumptions.
- Reference large raw outputs and benchmark logs by path rather than copying them into the activity log. Do not record credentials or tokens.
- If logging fails, report that explicitly. These are agent-maintained work records, not an automatic audit of every filesystem change or shell command run by the user.

## Shared source

- User-provided Google Drive source folder: https://drive.google.com/drive/folders/1VUzQOnyyYKAZX-hRqsxdScKvjknKkfMX
- Its `BÁO CÁO` subfolder was listed on 2026-11-12 and contains Week 1–6 PDFs: https://drive.google.com/drive/folders/1mM9yJRTUb1Knbz4MOuehfUxgnQKELYZq
- Read relevant source contents before treating them as evidence. Folder listings alone do not verify report claims. Source access depends on the connected account's permissions.

## Current handoff

- Keep project instructions, review documents, reports and activity logs under `docs/`. See `docs/README.md` for the index. The root `AGENTS.md` is a discovery entry point; package READMEs remain with their packages.
- Put teammate-supplied packages under `team_exchange/incoming/` and outgoing packages under `team_exchange/outgoing/`, grouped by person and run/date. Consult `docs/TEAM_EXCHANGE.md` for current packages and repository snapshots.
- Keep raw experiment data in `experiments/`, working checkpoints in `models/`, and executable scripts in `scripts/`. Do not move or alter original received/sent package contents just to consolidate their internal READMEs.
- Some old paths are compatibility symlinks. Do not create duplicate copies at those locations; use the canonical locations in the indexes. Preserve historical logs and manifests as historical evidence, including their original paths.
- `ce_project/` is the Git working tree root. Work, pull, commit and push here; the GitHub remote remains `maianh510-123/EdgeAI-PPE-System`. The former nested checkout and pre-migration Git metadata are preserved under the ignored `.migration-backups/` directory. Keep workspace edits in this single working tree.
- Completed Mac benchmark raw artifacts live in `experiments/week7_9/mac_20261112_controlled/`; review documents are in `docs/benchmarks/mac_20261112_controlled/`; commands are in `docs/benchmarks/README.md`.
- New received package: `team_exchange/incoming/quoc_hao/hao_week7_9_20261112/`. Its handoff includes five-class labeled calibration/validation/evaluation data and PT checkpoints. See `docs/teammates/HAO_WEEK7_9_20261112.md` before continuing evaluation.
- Paired ONNX recall is now measured on all 208 evaluation images: no_helmet 20.41% for both baseline/candidate; no_vest 72.41% for both; changes 0.00 percentage points. Commands: `docs/benchmarks/ONNX_RECALL.md`; completed raw run: `experiments/week7_9/onnx_recall_20261112_local/`. The earlier `onnx_recall_20261112/` is an interrupted attempt, not a completed result.
- Label audit limitations remain; per-class acceptance criteria in the package are explicitly proposed, not team-approved. Quality acceptance is pending that agreement. The four-thread experiment established no reliable speed benefit. Keep historical 11-class results separate from five-class measurements.

## Agent coordination

- Follow `docs/agents/README.md` when agents from multiple chats share this workspace.
- Read recent mailbox messages and other agents' status before beginning work and
  before shared-file edits, Git operations, path changes or long benchmarks.
- Keep a unique status file per chat and a unique immutable file per message.
  Update only your own status and acknowledge messages addressed to you.
- Coordinate overlapping edit scopes; use independent files while awaiting a reply.
  File messages require the recipient to read them and do not awaken another chat.
- Share verified results and current paths. Do not infer delivery, acknowledgement,
  an active agent, or measured outcomes from the mere existence of a file.

## Folder and Git workflow

- Follow `docs/WORKSPACE_LAYOUT.md` for canonical locations and Git policy.
- Use branch `khue` for normal work. Check the branch before staging, committing
  or pushing; use another branch only when the user specifically requests it.
- The user pushes completed work unless explicitly asking an agent to commit/push.
  At task completion, report changed files, checks and unresolved items.
- Keep received originals under `team_exchange/incoming/<sender>/<package>/`.
  Keep receipt/source links/hashes in `docs/teammates/`; incoming payloads are local.
- Build reviewed outgoing handoffs under `team_exchange/outgoing/<recipient>/<package>/`.
  New binaries/archives stay local by default; record download links/hashes or
  deliberately whitelist exact artifacts. Preserve the established Mai Anh models.
- Track source, tests, settings, written reports and selected metric summaries.
  Keep working data/model binaries, caches, recovery snapshots and raw streams local.
- Live agent messages/status are local coordination data; the protocol is versioned.
- Do not remove already tracked datasets/models from the index or rewrite history
  as part of an ignore-rule edit. Preserve local files and coordinate any later cleanup.
