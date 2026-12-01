# Rerun with the uploaded five-class models

Run from `ce_project`. The dataset and video scripts default to the `week6-5class` model set (`helmet`, `no_helmet`, `person`, `vest`, `no_vest`). The original checkpoints remain available with `--model-set legacy`.

The active five-class checkpoints use `models/{name}/{name}_best.pt` and `models/{name}/{name}_best.onnx`. Old 11-class checkpoints are preserved under `models/{name}/legacy_11class/`. The dated folders under `models/{name}/week6_5class_full_20261105/` retain the original imported weights and initial ONNX exports.

Regenerate exports only after intentionally changing a checkpoint:

```sh
.venv/bin/python scripts/week6/export_models.py
```

Compare PyTorch and ONNX outputs on the 141 existing test images:

```sh
.venv/bin/python scripts/week6/compare_dataset.py --out experiments/week6/dataset_comparison_retest
```

Run all four model/backend combinations on the local videos (150 sampled frames per video by default):

```sh
.venv/bin/python scripts/week6/test_videos.py --max-frames 150 --out experiments/week6/video_results_retest
```

For a quick check use `--max-frames 2`; to run only PyTorch add `--models yolo11n_pt yolo26n_pt`. Repeating a command replaces its outputs; choose a new `--out` to preserve a run. Without `--out`, the default remains `experiments/week6/week6_5class_full_20261105_local_rerun/`.

Reports include checkpoint paths, SHA-256 hashes and class names. The latest explicit class check is `experiments/week6/model_classes_retest.json`. These Week 6 scripts use confidence 0.25 by default; the imported `selection.json` records 0.17617617617617617 for selected YOLO11n. Use `--conf` to explicitly select the operating threshold.

Backend comparison measures agreement, not labeled accuracy. The available local dataset has 11 classes; the uploaded checkpoints have five. The training configuration refers to `construction-ppe-5class-curated`, whose exact labels/split are unavailable locally. Do not directly match five-class model IDs against old 11-class labels.

After the complete default rerun finishes, package the handoff:

```sh
.venv/bin/python scripts/week6/prepare_handoff.py
```

The packager reads the default local rerun directory, not the explicit `_retest` directories shown above. It verifies 16 video runs and the 141-image consistency results, and refuses to overwrite an existing package. Its destination is now `team_exchange/outgoing/mai_anh/handoff_to_maianh/week6_5class_full_20261105/` plus a matching ZIP. It includes both checkpoints/exports, wrapper, class-name adapter, raw video outputs, reports, dependency versions and hashes.

The imported training/evaluation evidence is under `team_exchange/incoming/quoc_hao/week6_5class_full_20261105/`; the old experiment path remains a compatibility link.
