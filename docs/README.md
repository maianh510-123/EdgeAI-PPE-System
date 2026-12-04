# Project documents and checks

Start here for workspace instructions, benchmark findings, reports and work history. All paths mentioned in commands are relative to the `ce_project` root.

## Instructions and history

- [Canonical folders, Git ignore rules and khue workflow](WORKSPACE_LAYOUT.md)
- [November 27 cleanup and which five-class files to use](workspace/CLEANUP_2026-11-27.md)
- [Folder-policy checks](workspace/folder_policy_verification_20261112.json)
- [Existing tracked local-artifact inventory](workspace/tracked_local_artifacts_20261112.json)

- [Agent mailbox and coordination protocol](agents/README.md)

- [Project working instructions](PROJECT_INSTRUCTIONS.md)
- [Activity logging instructions](logs/README.md)
- [November 27 work log](logs/2026-11-27.log)
- [Teammate packages and shared Drive sources](TEAM_EXCHANGE.md)
- [Hào's new Weeks 7–9 package: receipt and entry points](teammates/HAO_WEEK7_9_20261112.md)
- [Directory move record](workspace/moves_2026-11-12.json)
- [Organization verification](workspace/organization_verification_2026-11-12.json)

## Benchmark review

- [December 2 YOLO11n export, parity check and Mac benchmark](benchmarks/2026-12-02_yolo11n_dec01/RESULTS.md)
- [Weeks 7–9 commands and method](benchmarks/README.md)
- [Repeat the paired ONNX recall test](benchmarks/ONNX_RECALL.md)
- [Completed 208-image ONNX before/after recall](benchmarks/onnx_recall_20261112_local/RESULTS.md)
- [Week 6 rerun instructions](benchmarks/WEEK6_RERUN.md)
- [Five-class baseline and before/after tables](benchmarks/mac_20261112_controlled/RESULTS.md)
- [Evidence, checkpoint hashes and pending quality criteria](benchmarks/mac_20261112_controlled/EVIDENCE.md)
- [LaTeX-ready write-up](benchmarks/mac_20261112_controlled/writeup.tex)
- [Raw measured logs and machine-readable results](../experiments/week7_9/mac_20261112_controlled/)
- [Original benchmark verification](../experiments/week7_9/mac_20261112_controlled/verification.json)
- [Historical Week 5 comparison: 11-class](benchmarks/week5_comparison_generated.tex)

## Reports and references

- [Phase 1 draft PDF](reports/PPE_Phase1_Draft/main.pdf) and [LaTeX source](reports/PPE_Phase1_Draft/main.tex)
- [Weekly reporting handoff for the Khuê project](reports/WEEKLY_HANDOFF.md)
- [Previous local reports](reports/previous_reports/)
- [Week 10 Chapter 4 handoff](reports/week10/README.md)
- [November 27 YOLO11n video test](../train_27_11_2026/README.md)
- [Local Week 6 report folder](reports/week6/) (currently empty)
- [Research PDFs](references/)
- [Repository documentation](repository_docs/)
- [Repository README](repository_README.md)
- [Repository changelog](repository_CHANGELOG.md)

The old `directory_structure.txt` and `new_structure.txt` are retained under `workspace/` as historical listings/proposals; they do not describe the current tree.

## Current organization

```text
ce_project/
  AGENTS.md                 entry point to these instructions
  docs/                     instructions, review documents, reports, references, logs
  team_exchange/
    incoming/               packages received from teammates
    outgoing/               packages prepared for teammates
  scripts/                  executable tools
  models/                   active and legacy working checkpoints
  datasets/                 working datasets and videos
  experiments/              raw measurements and generated data
  src/                      implementation
  .git/                     Git metadata for this workspace
```

Selected old paths are symlinks for compatibility with scripts and historical records; they are not duplicate copies. Original handoff READMEs stay inside their packages. Repository-owned documentation remains tracked in its repository and is accessible through links here. New generated benchmark review files go under `docs/benchmarks/<run>/`.

## Git workflow

`ce_project` is now the repository root. Run Git commands here; no nested clone or manual copying is needed. The active branch is preserved. See [Git migration and rollback](workspace/GIT_MIGRATION.md) for the backup, merge policy and review steps.
