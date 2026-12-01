# Minh Khuê: Weeks 7–9, Mac software measurements

Raw logs and machine-readable tables: [experiment folder](../../../experiments/week7_9/mac_20261112_controlled/). Source filenames below refer to that folder.

## Week 7 baseline

| Case | Mean ms | P95 ms | FPS | Process CPU % | Mean / peak RSS MiB | ONNX MiB | Source |
|---|---:|---:|---:|---:|---:|---:|---|
| yolo11n_fp32 | 37.03 | 40.95 | 27.00 | 396.9 | 350.5 / 376.4 | 10.08 | `yolo11n_fp32_block[0-2]{.json,_timings.jsonl,_resources.jsonl}` |
| yolo26n_fp32 | 30.45 | 36.37 | 32.85 | 396.6 | 328.4 / 379.0 | 9.30 | `yolo26n_fp32_block[0-2]{.json,_timings.jsonl,_resources.jsonl}` |

## Week 9 before/after

| Case | Mean ms | P95 ms | FPS | Process CPU % | Mean / peak RSS MiB | ONNX MiB | Source |
|---|---:|---:|---:|---:|---:|---:|---|
| yolo11n_fp32 | 37.03 | 40.95 | 27.00 | 396.9 | 350.5 / 376.4 | 10.08 | `yolo11n_fp32_block[0-2]{.json,_timings.jsonl,_resources.jsonl}` |
| yolo11n_threads4 | 35.95 | 38.44 | 27.82 | 397.9 | 355.6 / 377.1 | 10.08 | `yolo11n_threads4_block[0-2]{.json,_timings.jsonl,_resources.jsonl}` |

Mean latency change: -2.93%; speed ratio: 1.030x. Between-block timing drift exceeds this small observed difference, so a reliable optimization benefit is not established. Retain the original baseline pending further validation.

| Violation class | Original recall | Candidate recall | Change (pp) | Allowed drop (pp) | Decision |
|---|---|---|---|---|---|
| no_helmet | 20.41% | 20.41% | +0.00 | 0 proposed; unapproved | Pending team agreement |
| no_vest | 72.41% | 72.41% | +0.00 | 0 proposed; unapproved | Pending team agreement |

Source: [paired ONNX evaluation logs](../../../experiments/week7_9/onnx_recall_20261112_local/), 208 curated images, matching IoU 0.5. All image/label hashes verified. Known annotation issues and prior test inspection remain. The quality workload differs from the 141-image speed workload; each uses identical inputs within its own comparison.

Per-class change is `100 * (recall_after - recall_before)` percentage points. Recall requires TP / (TP + FN) on the same frozen, labeled split at a fixed confidence and agreed matching IoU. Do not substitute backend agreement for recall.

## Protocol and limits

- Apple M1, 8 GiB installed RAM, macOS arm64. Exact software versions and timestamps are in every block JSON.
- 3 fresh-process blocks per case, 141 identical decoded images per block, 20 excluded warm-ups per process. All 423 measured calls per case are pooled for mean and linearly interpolated P95; no outliers removed. Run-level means remain in `summary.json`.
- FP32, batch 1, 640×640, CPUExecutionProvider, sequential graph execution, all graph optimizations, inter-op threads 1; baseline intra-op threads 0 (automatic), candidate 4. OpenCV threads 1. Confidence 0.17617617617617617, class-aware NMS IoU 0.7, max 300 detections. Both measured exports return raw [1,9,8400] outputs and use identical postprocessing.
- Latency covers letterbox/RGB/FP32 preprocessing, ORT execution and postprocessing from an already decoded image. It excludes IO/decode, model loading, warm-up, logging, coordinate rescaling, display, event logic and network. FPS = 1000 / mean pipeline ms; inference-only means are separately recorded. This standalone harness does not measure full demo/video throughput.
- CPU is worker user+system CPU time / wall time ×100; 100% is one logical core, so values may exceed 100%. RAM is whole-worker RSS sampled every 50 ms, including the decoded image corpus, runtime and model; peak is sampled, not the OS lifetime high-water mark. Aggregate RAM means pool samples. Parent/orchestrator RAM is excluded.
- The environment had cloud-offloaded files and slow imports. Measurements use a clean temporary environment; all images are decoded and warm-up completed before timing. Existing checkpoints and demo defaults were not changed. There is no temperature, affinity, power-mode or background-load control, so do not interpret small differences as universal speedups. These results establish no edge-device performance or power consumption.

Prediction check (first block, all 141 images): `{"images": 141, "shape_matches": true, "class_ids_identical": true, "max_box_abs_difference_px": 0.0, "max_confidence_abs_difference": 0.0, "note": "Same row/order comparison on 640x640 detections; no ground-truth labels."}`

See `EVIDENCE.md` for Week 6 reuse, checkpoint provenance, configuration discrepancies and missing quality inputs.
