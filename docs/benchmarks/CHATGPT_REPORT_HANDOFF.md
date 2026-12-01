# Minh Khuê — Weeks 7–9 report handoff

Prepared by Rowan-work manager from completed local results on 12 November 2026. This file contains the measured values and qualifications needed to finish the report. No additional benchmark run is needed merely to write up these results.

## 1. How to open the work

In Finder, press **Command–Shift–G** and paste:

```text
/Users/khuenguyen/Documents/bk/bk_2026-2027/261/ce_project/docs/benchmarks
```

Open Markdown files in VS Code or a text editor. In VS Code, use **Command–Shift–V** to preview a Markdown file. LaTeX files can be opened in a text editor and their contents copied into the team's report.

Read these files in order:

1. [Combined results](mac_20261112_controlled/RESULTS.md): baseline, optimization, resources and measured recall in one place.
2. [Combined LaTeX-ready write-up](mac_20261112_controlled/writeup.tex): insert/adapt to the team's report template. Source was inspected; it has not been compiled against that template.
3. [Evidence audit](mac_20261112_controlled/EVIDENCE.md): Week 6 reuse, model provenance and historical limitations. Its top update identifies the completed recall evaluation; older missing-label notes describe the earlier state.
4. [Detailed recall results](onnx_recall_20261112_local/RESULTS.md) and [repeat instructions](ONNX_RECALL.md).

For ChatGPT, attach this Markdown file or copy its entire contents into the conversation. Supply your existing report/template too if you want matching style. The measurements are included below; the local links provide navigation within the workspace.

## 2. Copy this instruction to ChatGPT

> Help me finish Minh Khuê's Weeks 7–9 section of our Edge AI PPE monitoring project report, using the measured results and qualifications in this handoff. Follow the language and structure of my existing report/template. Produce concise LaTeX-ready prose, a five-class baseline table, a before/after performance table, and a violation-class recall comparison. Explain the benchmark procedure, the one tested ORT optimization, the actual findings and the remaining limitations. Preserve the values, units, checkpoint identity, runtime and workload distinctions. State that recall did not change, that a reliable speed benefit was not established, and that quality acceptance remains pending team agreement on proposed limits. Keep Week 5 resource figures tied to 11-class checkpoints. Present these as Mac software measurements. Do not describe FP16/INT8 conversion, retraining, deployment approval, edge-device testing or a new blind test as completed. The report can be finished now with the remaining decisions explicitly marked pending.

## 3. What was completed

**Week 7 — Five-class baseline:** inspected Week 6 CPU timing files, backend-agreement results and video logs. Those records were reusable for their original purposes but did not provide comparable five-class ONNX CPU utilization and RAM measurements. Ran a controlled local benchmark of both current five-class ONNX exports, producing latency, P95, FPS, process CPU, RAM and model-size results. Kept Week 5 11-class resource figures separate.

**Week 8 — Configuration and quality inputs:** verified selected checkpoint hashes, five-class mapping and operating threshold. Inspected Hào's new handoff, which supplied calibration/validation/evaluation data, manifests and proposed quality gates. The originally missing evaluation files are now present. Imported package contents were retained unchanged.

**Week 9 — One optimization:** tested explicitly setting YOLO11n ORT intra-op threads to four instead of automatic (0). Both configurations use the same FP32 ONNX file; this is runtime tuning, not quantization or a new trained model. Then measured both configurations on the same 208 labeled evaluation images and produced recall, TP/FP/FN and percentage-point changes. Saved reproducible scripts, commands, raw logs and LaTeX-ready tables.

Project support work: grouped instructions/review reports/logs under `docs/`, teammate packages under `team_exchange/incoming/` and `team_exchange/outgoing/`, and added daily activity logs. The separate file-management agent handled Git-root migration; that is workspace maintenance, not a benchmark result.

## 4. Exact baseline and tested change

- Host: Apple M1 Mac, 8 GiB RAM, arm64. Recorded runtime environment: macOS 27.2.1, Python 3.14.0, ONNX Runtime 1.31.1, NumPy 2.5.4, OpenCV 5.0.0; resource monitor psutil 7.2.2.
- Model: five-class YOLO11n, ONNX Runtime **FP32**, `CPUExecutionProvider`, batch 1, square **640 × 640** inputs.
- Confidence: **0.17617617617617617**; class-aware NMS IoU **0.7**; maximum detections **300**.
- Classes: 0 helmet, 1 no_helmet, 2 person, 3 vest, 4 no_vest.
- Runtime: sequential execution, all graph optimizations enabled, inter-op threads 1, OpenCV threads 1.
- Baseline: intra-op threads **0 (automatic)**. Candidate: intra-op threads **4**. No other setting or checkpoint changed.
- Active YOLO11n PT SHA-256: `06929aeb61052251dc9cf72e6499512bc9e39fddc5361331deddad862a6adc3c`.
- Active YOLO11n ONNX SHA-256: `352b16124f38dd09dd4bb97948a0f6c7517ec1bc8892b772860c5c466f376570`.
- The five-class YOLO26n ONNX baseline uses the same measurement settings. Its SHA-256 is `726b4ac2dbce30202120011e728af12305b1a65ef59daa4cd0770f598ed06e29`.

## 5. Speed and resource measurements

Measured on **141 identical decoded images**, three fresh-process blocks per configuration, one complete traversal per block, and **20 excluded warm-up calls per process**. This gives **423 timed calls per configuration**, 1,269 timed calls over the two baselines and one candidate. Case order rotates across the three blocks.

Latency covers letterbox/RGB/FP32 preprocessing, ORT inference and postprocessing. It excludes file reading/decoding, loading, warm-up, output writing, original-image coordinate rescaling, display, event logic and network. It is a standalone software-pipeline measurement, not full camera-to-backend latency.

| Configuration | Mean latency (ms) | P95 latency (ms) | FPS | Mean process CPU (%) | Mean RSS (MiB) | Peak sampled RSS (MiB) | ONNX size (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| YOLO11n FP32, automatic threads | 37.03 | 40.95 | 27.00 | 396.9 | 350.5 | 376.4 | 10.08 |
| YOLO26n FP32, automatic threads | 30.45 | 36.37 | 32.85 | 396.6 | 328.4 | 379.0 | 9.30 |
| YOLO11n FP32, four threads | 35.95 | 38.44 | 27.82 | 397.9 | 355.6 | 377.1 | 10.08 |

Mean/P95 pool all 423 timed calls per configuration; P95 uses linear interpolation. FPS = 1,000 / mean latency in milliseconds. CPU is process user+system CPU time divided by wall time; **100% denotes one logical core**, so values above 100% are expected. RAM is whole-worker RSS, including the decoded image corpus/runtime/model, sampled every 50 ms; its sampled peak is not an OS lifetime high-water mark. MiB = 2^20 bytes. This is not incremental model-only memory.

The candidate's pooled mean latency was **2.93% lower**, approximately 1.03× the baseline's derived FPS. However, baseline block means were 34.71, 36.95 and 39.44 ms; candidate means were 34.22, 35.51 and 38.11 ms. Between-block drift exceeded the candidate difference. Temperature, affinity, power mode and background load were not controlled. **A reliable speed benefit was not established.** Retain the original baseline; no demo setting was changed. YOLO26n was faster in this workload, but this does not revise the frozen YOLO11n model-selection decision.

Source: [completed speed experiment](../../experiments/week7_9/mac_20261112_controlled/), especially `*_blockN.json`, `*_timings.jsonl`, `*_resources.jsonl` and `protocol.json`.

## 6. Measured before/after recall

Used Hào's **same 208-image evaluation split** for both configurations, containing **49 no_helmet** and **58 no_vest** annotations. All image/label hashes, dimensions and five-class label formats were verified. Original encoded bytes were staged in temporary local storage for reliable IO; each worker rechecked the copies' hashes. Received inputs were not altered.

Both configurations ran sequentially in fresh processes with the fixed model/settings above. Boxes were mapped to original-image coordinates. Evaluation used same-class, global descending-IoU greedy one-to-one matching at **IoU ≥ 0.5**, the screening rule documented by Hào. This evaluation matching threshold differs from NMS IoU 0.7.

| Class | Ground-truth instances | Baseline TP / FN | Candidate TP / FN | Baseline recall (%) | Candidate recall (%) | Change (percentage points) |
|---|---:|---:|---:|---:|---:|---:|
| no_helmet | 49 | 10 / 39 | 10 / 39 | 20.41 | 20.41 | 0.00 |
| no_vest | 58 | 42 / 16 | 42 / 16 | 72.41 | 72.41 | 0.00 |

Recall = TP / (TP + FN). Change = 100 × (candidate recall − baseline recall), in percentage points. Saved predictions were identical across all 208 images. This is a newly completed local ONNX comparison; Hào's imported PyTorch summaries were used only as supporting cross-checks.

The **141-image speed workload** and **208-image labeled quality workload** are different datasets with different purposes. Each configuration comparison uses identical inputs within its own workload; do not pool the datasets or confuse backend agreement with labeled recall.

Source: [completed quality experiment](../../experiments/week7_9/onnx_recall_20261112_local/), especially `comparison.json`, `baseline_auto.json`, `candidate_threads4.json`, both `*_predictions.jsonl`, `protocol.json` and `verification.json`.

## 7. Verification and limitations to report

- Seven evaluator regression checks passed, covering parity with the speed pipeline, coordinates, NMS, matching, labels and staged-copy corruption detection.
- Verified all 208 source image/label pairs and all 416 inference records. Reconciled saved class counts and checked model/manifest/script/prediction hashes. ONNX baseline TP/FP/FN also match all five classes in Hào's cached PT reference.
- The team has **not approved** Hào's proposed acceptance limits. His proposal permits zero recall loss per violation class. The observed change is 0.00 pp, but **formal quality acceptance remains pending team agreement**. No reliable performance benefit was established either.
- Original research labels have known errors and no independent human audit. The test split was previously inspected during audit; it is not a new blind deployment test. Report the numerical recall against these labels without claiming independently audited real-world accuracy.
- Edge hardware is still undecided. No edge-device, power-consumption, person-level compliance or camera-to-backend evaluation was performed.
- No retraining, FP16 conversion, INT8 conversion, model replacement or demo deployment was performed for this experiment. Only one optimization was required and tested.
- Week 5 CPU/RAM results belong to earlier **11-class** checkpoints. They are excluded from the new five-class resource table; do not claim resource improvements by comparing those figures directly.
- Proposed AP/mAP/precision gates are additional metrics beyond the original two-recall requirement. Add them only if the team adopts the entire proposed criteria file; do not claim this recall evaluation passes every proposed gate.

For reproducibility, retain the completed directories ending in `mac_20261112_controlled` and `onnx_recall_20261112_local`. The similarly named `mac_20261112` and `onnx_recall_20261112` are interrupted attempts, not completed results.

## 8. Scripts and exact completed commands

Run commands from the `ce_project` root. The temporary environment's pinned requirements are in `scripts/week7_9/requirements.txt`; setup is documented in [benchmark instructions](README.md) and [recall instructions](ONNX_RECALL.md).

```sh
# Completed speed measurement
/private/tmp/ppe_week7_9_env/bin/python -u scripts/week7_9/benchmark.py --out experiments/week7_9/mac_20261112_controlled

# Evaluator regression checks
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/test_evaluate.py

# Completed paired labeled evaluation
/private/tmp/ppe_week7_9_env/bin/python -u scripts/week7_9/evaluate.py --out experiments/week7_9/onnx_recall_20261112_local

# Generate combined tables and LaTeX from saved results
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/summarize.py --out experiments/week7_9/mac_20261112_controlled --quality experiments/week7_9/onnx_recall_20261112_local/comparison.json
```

Measurement commands refuse to overwrite an existing run; use a new output name for future repeats. No repeat is necessary just to finish formatting the current report. The final editorial work is to fit this verified content to the team's template and clearly retain pending decisions and limits.
