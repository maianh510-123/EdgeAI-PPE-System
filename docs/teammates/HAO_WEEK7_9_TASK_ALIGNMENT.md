# Hào's package compared with Minh Khuê's Weeks 7–9 task

Follow-up: the paired local ONNX evaluation described below is now complete. See [measured recall](../benchmarks/onnx_recall_20261112_local/RESULTS.md) and [reproducible commands](../benchmarks/ONNX_RECALL.md). Both violation-class recall changes are 0.00 pp; team agreement on quality limits remains pending. The mapping and checklist below describe the assessment made before that run.

Reviewed 2026-11-12 against the task given in this conversation. Conclusion: **the package directly supports the assigned work; it does not introduce a requirement for a separate project or extra optimization.** It provides the missing labeled split and supporting quality evidence, while local ONNX recall evaluation and the team's quality decision remain unfinished.

Package: [received files](../../team_exchange/incoming/quoc_hao/hao_week7_9_20261112/). Current local benchmark: [results](../benchmarks/mac_20261112_controlled/RESULTS.md).

## Requirement mapping

| Original requirement | What Hào provides | Status for Khuê |
|---|---|---|
| Week 7: same-Mac five-class ONNX baseline, mean/P95/FPS/CPU/RAM/file size | Matching PT checkpoints and provenance, but no replacement controlled ONNX resource benchmark | Already measured locally for both models. Keep the local table and raw logs. Do not substitute Hào's CPU inference runs. |
| Week 8: verify selected checkpoint/configuration | Same checkpoint hashes, class mapping, 640 square input, batch 1, confidence 0.17617617617617617, NMS IoU 0.7, max 300 detections | Directly aligned. His `inference_config.json` describes a PyTorch research baseline; retain the locally recorded ONNX Runtime configuration for your measurements. |
| Week 8: find labeled evaluation split | 208 evaluation images/labels and manifest, plus 211 validation and 128 calibration pairs | The missing-file blocker is resolved. Freeze the provided evaluation manifest and identify its version/hash in the quality results. Label quality limitations remain. |
| Week 8: document agreed recall-drop limits | `acceptance_criteria_PROPOSED.json` proposes 0 percentage-point recall loss for each violation class | Still no team-approved limit. Document the proposal and keep acceptance pending until agreement; numerical evaluation can proceed meanwhile. |
| Week 9: test one supported optimization | No FP16/INT8/optimized ONNX candidate; calibration data is supplied for possible INT8 work | The existing automatic-to-four-thread ORT test satisfies “test one optimization.” A new precision conversion is optional. No reliable performance benefit was established by the small observed timing difference. |
| Week 9: before/after no_helmet/no_vest recall and percentage-point changes | Fixed-threshold PyTorch predictions and TP/FP/FN, plus a specified same-class one-to-one matcher at IoU ≥ 0.5 | Run local ONNX baseline and candidate on the same 208 evaluation images using one evaluator and frozen settings. Sender PT numbers cannot fill the local ONNX before/after rows. |
| Deliver scripts, commands, raw logs, tables, LaTeX report | Sender analysis/build scripts, manifests and research report | Existing speed artifacts remain valid. Add portable local quality-evaluation commands, paired prediction/TP/FP/FN logs, and update the current comparison and LaTeX. This is completion of the original task. |

## What can be reused

- Model identity and frozen operating threshold: checkpoint receipt verification matched both received PT files to the active five-class Week 6 PT files.
- `handoff/dataset/data.yaml`, split lists, five-class image/label files and manifests. The evaluation manifest has 208 images with 49 no_helmet and 58 no_vest annotations.
- Matching definition in `handoff/provenance.json`: same-class, global descending-IoU greedy one-to-one matching at IoU 0.5. This **evaluation matching IoU** differs from the **NMS IoU 0.7**.
- Hào's fixed-threshold PT counts as an imported reference. For YOLO11n: no_helmet TP=10/FN=39, recall 20.41%; no_vest TP=42/FN=16, recall 72.41%. These are measurements against the existing research labels, not independently audited deployment accuracy and not the local ORT candidate result.
- Existing local timing logs and file-size/resource table. The 141-image unlabeled speed workload and 208-image labeled evaluation workload serve different purposes. They need not contain identical images, provided every compared configuration uses the same respective workload and both are clearly named.

The source and cached-result checks are recorded in [alignment checks](../workspace/hao_week7_9_task_alignment_checks.json). Recomputing cached prediction counts verifies score arithmetic and consistency of cached ground-truth class counts with the package manifest; it is not new model inference or a human annotation audit. All declared image/label paths exist. The earlier import receipt verified all 1,196 transferred files; a redundant full rehash against the sender's manifests was stopped when cloud-offloaded reads stalled, so no additional complete sender-manifest hash validation is claimed here.

## Remaining work within the original task

1. Add a portable local ONNX evaluator using the active five-class export, CPUExecutionProvider and the exact baseline/candidate session options. Keep received files unchanged and write new outputs under `experiments/week7_9/<evaluation-run>/`.
2. Use all 208 evaluation images and the same frozen confidence, preprocessing, NMS and matching rule for both configurations. Save input/export/runtime identifiers, per-image predictions and class TP/FP/FN.
3. Fill both violation-class rows: baseline recall, candidate recall, and `100 × (candidate recall − baseline recall)` in percentage points. Preserve the performance result as a small observed difference without an established speed benefit. Do not assume zero recall change merely because the earlier 141-image outputs matched.
4. Update the existing tables and LaTeX-ready write-up. Mark whether any limits were team-approved. Until then, report measured recall changes with a pending acceptance decision.

Hào's `run_analysis.py` and `build_handoff.py` contain absolute paths to his workspace and inherited audit files. They are provenance/reference scripts, not ready-made local ONNX before/after commands. `handoff/prepare_paths.py` only generates dataset paths; it does not perform evaluation. Avoid importing the analysis/build modules just to get a matcher: they configure the environment and depend on sender-specific files.

## Supporting material, not additional mandatory deliverables

- The 128-image calibration set is only needed if choosing INT8. The existing thread-count candidate does not require calibration.
- Confidence sweeps, error triage, HTML gallery and annotation proposals belong to Hào's accuracy/data work. Cite them as context; Khuê need not repeat them to complete the requested benchmark.
- Retraining, new annotation campaigns, person-to-PPE association, event-level compliance, communication/buffer/retry and camera-to-backend timing are outside this task. Edge-device measurements remain a later step once the team selects hardware.
- Overall mAP50–95, per-class AP50 and precision are additional proposed gates. They were not required by the original request, which asks for the two violation recalls. If the team adopts the entire proposed criteria file, add those metrics to both baseline and candidate evaluation; do not call a recall-only result a pass of all proposed gates.

## Limits that must stay visible

The package states known label errors, no independent human ground-truth audit, and prior inspection of the test split during audit. A repeated comparison on these labels is still useful as a research regression check. It does not establish suitability for deployed safety alerts. Scene-group overlap checks only cover the provided known group IDs, not undiscovered near-duplicate scenes. AP figures in Hào's report are inherited Week 6 results, not newly measured optimized-candidate AP.
