# Teammate packages and sources

Use [team_exchange/](../team_exchange/) as the single browsing location for received and outgoing packages. Keep each package intact, with its README, manifests and checkpoints. These folders record package provenance; an outgoing package's existence does not prove it was delivered to a teammate.

## Received

- [Quốc Hào: Weeks 7–9 package, received November 12](../team_exchange/incoming/quoc_hao/hao_week7_9_20261112/) — original package moved intact from Downloads. Includes 128 calibration, 211 validation and 208 evaluation image/label pairs, research results, gallery and checkpoint handoff. See [local receipt and review pointers](teammates/HAO_WEEK7_9_20261112.md).
- [Quốc Hào: imported Week 6 five-class run](../team_exchange/incoming/quoc_hao/week6_5class_full_20261105/) — earlier training/evaluation records and benchmark evidence. The labeled data arrived later in the Weeks 7–9 package above.
- [Original synchronization manifest](../team_exchange/incoming/quoc_hao/week6_5class_full_20261105_sync_manifest.json) — records the earlier sync; its recorded destination paths are historical.
- [Repository snapshot of the Week 6 run](../team_exchange/incoming/repository_snapshot/) — compatibility link to the tracked `week6_5class_full_20261105/` run in this working tree.

## Outgoing

- [Mai Anh: integration handoff folder](../team_exchange/outgoing/mai_anh/handoff_to_maianh/) — includes the root handoff and the dated five-class package, its manifest, models and detection outputs.
- [Existing handoff archive](<../team_exchange/outgoing/mai_anh/handoff_to_maianh 2.zip>) — existing ZIP moved without repacking; its contents are an archived snapshot and may differ from later folder updates.
- [Repository handoff snapshot](../team_exchange/outgoing/repository_snapshot/) — compatibility link to the same canonical outgoing handoff folder; the nested checkout is no longer used.

`scripts/week6/prepare_handoff.py` now targets `team_exchange/outgoing/mai_anh/handoff_to_maianh/<run>/` for future packaging. It continues to refuse to overwrite an existing package.

## Google Drive sources

- [Shared project source folder](https://drive.google.com/drive/folders/1VUzQOnyyYKAZX-hRqsxdScKvjknKkfMX)
- [Team reports folder](https://drive.google.com/drive/folders/1mM9yJRTUb1Knbz4MOuehfUxgnQKELYZq)
- [Week 6 report](https://drive.google.com/file/d/1I8NRutCx6Fj4XDquQQiUsbwyr9AVfhYr/view)

Folder listings were checked on 2026-11-12 and showed Week 1–6 PDFs. Their contents have not yet been reviewed as part of the source-setup/reorganization tasks. `PLAN_EdgeAI_PPE` is a shortcut whose destination was not returned by the connector. Confirm source contents before changing benchmark conclusions or quality criteria.

## New packages

Place future received packages in `team_exchange/incoming/<person>/<date-or-run>/`, and prepared outgoing packages in `team_exchange/outgoing/<person>/<date-or-run>/`. Record origin/destination, date, contents and validation in the daily work log. Retain original manifests and archives. Do not infer that a received dataset has the correct five-class mapping from its folder name alone.

## Folder and publishing rules

The [incoming guide](../team_exchange/incoming/README.md) defines received originals:
local payloads ignored by Git, with versioned receipts and source links in
`docs/teammates/`. The [outgoing guide](../team_exchange/outgoing/README.md) defines
selected finished handoffs. Existing approved Mai Anh model files remain explicitly
included; new model binaries and compressed archives stay local unless reviewed.

Use `khue` as the normal working branch. The user pushes finished work after
reviewing staged changes. An outgoing package's existence or push is not a
recipient acknowledgement. See [the complete policy](WORKSPACE_LAYOUT.md).
