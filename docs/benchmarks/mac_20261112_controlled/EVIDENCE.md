# Evidence audit: Weeks 7–9

Latest status: the paired local ONNX recall evaluation has completed on all 208 labeled evaluation images. Baseline and four-thread candidate both have no_helmet recall 20.41% (10 TP / 39 FN) and no_vest recall 72.41% (42 TP / 16 FN), changes 0.00 percentage points. All evaluation image/label hashes passed. See [recall results](../onnx_recall_20261112_local/RESULTS.md) and [repeat commands](../ONNX_RECALL.md). Quality acceptance remains pending team agreement; the earlier missing-label/evaluation statements below are historical.

Update after the original audit: Hào's new package has arrived with labeled calibration/validation/evaluation files. See [receipt and review pointers](../../teammates/HAO_WEEK7_9_20261112.md). The missing-label statements below describe the state when the benchmark was run. Paired local ONNX recall and team approval of the proposed limits remain pending; original measurements are unchanged.

Original local audit: 2026-11-12, before the controlled run. This review copy was restored and its paths clarified during the same day's directory organization. Paths below are relative to `ce_project`; historical artifact contents and raw measurements were not changed. The Drive source link was supplied afterward, and Drive report contents have not yet been reviewed.

## Week 6 reuse

| Existing source | Evidence | Treatment |
|---|---|---|
| `team_exchange/incoming/quoc_hao/week6_5class_full_20261105/{yolo11n,yolo26n}_cpu_benchmark.json` | Both have 60 raw timings, 10 warm-ups and four threads. YOLO11n mean/P95 22.397/24.234 ms; YOLO26n 23.633/25.987 ms. | Historical CPU timings only: these JSONs do not identify the ONNX hash/provider or timing boundary, and have no CPU-utilization/RSS samples. |
| Imported `environment.json`, `status.json` in that package | arm64/MPS training provenance and four CPU benchmark threads; source paths identify Quốc Hào's workspace. | Does not establish measurements on Minh Khuê's Mac with the current ONNX exports. |
| `experiments/week6/week6_5class_full_20261105_local_rerun/dataset_comparison/combined_summary.json` and per-image CSVs | Five-class hashes; backend agreement on 141 images at confidence 0.25/NMS IoU 0.7. Matched 736/736 YOLO11n and 694/694 YOLO26n detections. | Reuse as backend consistency evidence at that setting, not labeled recall or proof at confidence 0.176176. |
| `experiments/week6/week6_5class_full_20261105_local_rerun/video_results/video_summary.json` and 16 frame JSONLs | Four videos, two models, two backends, 150 sampled frames each; predict mean/P95 and derived FPS at confidence 0.25. | Video-workload results only. No comparable CPU-utilization/RSS records; do not pool with the new image workload. |
| Outgoing handoff READMEs, `src/inference/inference_wrapper.py`, `docs/benchmarks/WEEK6_RERUN.md` | CPU, square 640, default confidence 0.25, NMS IoU 0.7. | Threshold discrepancy: selection record specifies 0.17617617617617617. New cases explicitly use the latter; wrapper defaults were not changed. |

New, identical-workload measurements were required for the full five-class resource table. `RESULTS.md` uses only the completed controlled run; source filenames refer to `experiments/week7_9/mac_20261112_controlled/`. Mean, P95 and FPS have the same timing boundary.

## Week 5 remains 11-class evidence

`experiments/week5/results/*_onnx_isolated_resources.json` records:

| Historical 11-class ONNX model | Mean process CPU % | Mean RSS MiB | Peak RSS MiB |
|---|---:|---:|---:|
| YOLO11n | 359.394 | 262.244 | 334.688 |
| YOLO26n | 319.458 | 210.391 | 409.156 |

The procedure differs and uses 20 warm-ups. The resource JSONs do not embed checkpoint hashes, so byte-level attribution cannot be established from those files alone. Project context identifies these as 11-class results. Legacy models remain under `models/{name}/legacy_11class/`. These figures are excluded from the five-class table and cannot establish a RAM reduction. Week 4 PyTorch measurements are outside the ONNX table.

## Week 8: checkpoint and runtime

The workers recomputed hashes matching active sidecars and Week 6 comparison records:

| Artifact | SHA-256 |
|---|---|
| `models/yolo11n/yolo11n_best.pt` | `06929aeb61052251dc9cf72e6499512bc9e39fddc5361331deddad862a6adc3c` |
| `models/yolo11n/yolo11n_best.onnx` | `352b16124f38dd09dd4bb97948a0f6c7517ec1bc8892b772860c5c466f376570` |
| `models/yolo26n/yolo26n_best.pt` | `d61bec1284c2c1383118fc50f47bdb851f14ce987838802b07ed4e5b0d42375c` |
| `models/yolo26n/yolo26n_best.onnx` | `726b4ac2dbce30202120011e728af12305b1a65ef59daa4cd0770f598ed06e29` |

`models/active_model_set.json` and loaded metadata agree: IDs 0 helmet, 1 no_helmet, 2 person, 3 vest, 4 no_vest. Both ONNX inputs are FP32 [1,3,640,640]; outputs [1,9,8400]. YOLO11n ONNX is 10,568,446 bytes; YOLO26n is 9,750,708 bytes. Tables use MiB (2^20 bytes).

Imported `selection.json` selects YOLO11n at **0.17617617617617617**, frozen before the recorded test; selection criterion is mean validation AP50–95 for no_helmet/no_vest. It does not specify acceptable recall drops.

The shared wrapper delegates runtime setup to Ultralytics without pinning ORT version/thread count. New measurements explicitly use ORT 1.31.1, CPUExecutionProvider, FP32, batch 1, square 640, the selected confidence, IoU 0.7, max 300 detections, OpenCV threads 1, sequential execution, all graph optimizations, inter-op threads 1, and automatic intra-op threads (0) for both baselines. This defines a standalone controlled baseline, not proof every demo process already uses these exact session settings. Per-block environment logs own the measured configuration.

## Pending quality inputs

- Exact curated five-class split is documented by reference but absent locally. Imported training `args.yaml`, `status.json`, and `environment.json` refer to Quốc Hào's `construction-ppe-5class-curated`. Its recorded manifest SHA-256 is `b7a806c38644c50772f91b6ccb99c660d90b06b00c0d06bd9e639dce743bda74`. `benchmark_images.json` is selected image/label hash records, not full split membership or labels.
- Available `datasets/construction-ppe/data.yaml` is 11-class: ID 1 gloves, ID 4 goggles, no_helmet ID 7, no no_vest. Its labels cannot evaluate the five-class models by direct ID matching. The 141 images are still usable for unlabeled speed tests.
- Imported `yolo11n_test_metrics.json` matches the PT hash and records Box-R 0.08163265 for no_helmet (49 instances), 0.65517241 for no_vest (58 instances). These PT summaries are not new ONNX before/after recall at the fixed operating point, and are excluded from the quality table.
- `status.json` calls labels AI-assisted first-pass labels with independent human ground-truth audit outstanding. Ask Quốc Hào to confirm the intended split and audit status when files arrive.
- No agreed maximum per-class recall drops were found in the inspected local handoff/configuration/report evidence. No team limit is invented.

Required: frozen curated images, YOLO labels, split membership, five-class YAML/manifest, audit status, matching-IoU/evaluation procedure, and allowable recall loss in percentage points for each violation class. Freeze criteria before reviewing candidate labeled results. Use one-to-one same-class ground-truth matching, recall TP/(TP+FN), and change 100 × (recall_after − recall_before). Zero-positive classes are undefined, not 0% recall. Both before/after recalls, percentage-point changes and acceptance decisions remain pending.

## Week 9 experiment

The sole change was YOLO11n ORT intra-op threads: automatic (0) to explicitly four. This CPU option preserves the FP32 checkpoint and needs no calibration data. Four threads was chosen before results, without a setting sweep. [ORT thread documentation](https://onnxruntime.ai/docs/performance/tune-performance/threading.html).

Pooled mean latency decreased 2.93%, 37.03 to 35.95 ms. Baseline block means were 34.71, 36.95, 39.44 ms; candidate 34.22, 35.51, 38.11 ms. Between-block drift exceeds the candidate effect. Similar ~397% CPU use shows no material CPU-utilization reduction. This is a small observed difference, not an established optimization benefit; retain the original baseline pending target-device measurement and the quality decision. No demo setting or model changed.

First-block detections on all 141 images were identical in count, IDs, boxes and confidence. Subsequent verification (`verification.json`) found identical prediction JSONLs across all three blocks. This unlabeled consistency check is not recall.

## Measurement limits

Apple M1, 8 physical/logical cores, 8,589,934,592 bytes RAM. Per-block logs record macOS and package versions. Cloud-offloaded environment files stalled original imports; the completed run used `/private/tmp/ppe_week7_9_env`, with images decoded and warm-ups complete before timing. `experiments/week7_9/mac_20261112/` is an interrupted setup attempt; do not aggregate it.

Latency includes preprocessing/ORT/postprocessing from decoded images, excludes IO/load/warm-up/logging/rescaling/display/events/network. RSS includes runtime, models and decoded corpus; 50 ms sampled peak is not OS lifetime high-water mark. CPU 100% denotes one logical core. Background load, temperature, affinity and power mode were not controlled; these are Mac software results, with no chosen-edge-device or power validation.
