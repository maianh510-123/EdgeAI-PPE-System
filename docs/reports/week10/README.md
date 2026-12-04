# Week 10 report

## December 2 update

- [Standalone PDF](output/pdf/week10_dec02.pdf) and [LaTeX source](week10_dec02.tex).
- [Technical handoff and reproduction commands](../../benchmarks/2026-12-02_yolo11n_dec01/RESULTS.md).
- [Phase 2 deployment plan](../../benchmarks/2026-12-02_yolo11n_dec01/DEPLOYMENT.md).
- [Run metadata](../../../experiments/phase1/2026-12-02_yolo11n_dec01/) and [benchmark summary CSV](../../../experiments/phase1/2026-12-02_yolo11n_dec01/benchmark/summary.csv). The raw streams and ONNX binary are kept locally.

The December 2 write-up uses the December 1 checkpoint. Build it from this
folder with `pdflatex week10_dec02.tex`. The legacy source and PDF below
record the November 19 Chapter 4 draft.

## November 19 Chapter 4 handoff

Completed on 19 November 2026 for Minh Khuê's Phase 1 draft. English follows the uploaded team reports. The original dated **MỤC TIÊU** schedule assigns Chapter 4 to Week 10 (16–22 November), with draft submission on **20 November 2026**. The separate 15-week PLAN sheet uses a different sequence; this handoff follows the user's requested Week 10 chapter deliverable and the dated objectives rather than silently treating those schedules as identical.

## Open and integrate

- `output/pdf/chapter4.pdf`: compiled standalone reading copy.
- `chapter4.tex`: Chapter 4 source. Opens with a short recap and includes the device feasibility study. Detailed prior results and the pipeline diagram are retained in the evidence package.
- `edge_feasibility.tex`: sourced Week 10 board compatibility and published performance comparison. Included by the chapter.
- `main.tex`: standalone report wrapper that starts chapter numbering at four.
- `references.bib`: BibTeX entries to merge into the team's bibliography.
- `tables/*.csv`: source data tables; `tables/*.tex`: generated report tables.
- `sources/source_index.json`: references to the team Drive reports. Local text snapshots stay outside Git.
- `evidence/graph_audit_20261119.json`: direct graph inspection, full model hashes, opsets, types and operators.
- `output/chapter4_week10_evidence.zip`: source, PDF, scripts and raw evidence together, preserving repository-relative paths.

To integrate with the team report, load the packages listed at the top of `chapter4.tex`, define `\newcommand{\chfourroot}{docs/reports/week10}` relative to the report build directory, then use `\input{docs/reports/week10/chapter4}`. Adjust that path if the folder is copied elsewhere. Merge `references.bib` into the report's bibliography and keep only the team's existing bibliography commands. Do not paste the standalone `\documentclass` wrapper into another report. Standalone compilation verifies this folder; integration with the team's original LaTeX template remains to be checked because its source was not supplied.

## Verified corrections and boundaries

- Correct **“ONNX Runtime FP3” to “ONNX Runtime FP32.”** FP32 input/output and all floating initializers are verified. Existing reviewed Week 4/5/7 reports use FP32; an exact standalone FP3 label was not found there. The revised chapter uses FP32 consistently.
- Both active five-class exports use **opset 18, IR 8, static [1,3,640,640] FP32 inputs and [1,9,8400] FP32 outputs**. YOLO11n is 10,568,446 bytes (10.0789 MiB), YOLO26n 9,750,708 bytes (9.2990 MiB). Both pass ONNX checker 1.23.2 on this review date.
- Embedded export metadata records Ultralytics 8.4.202 and producer PyTorch 2.15.0. This is export provenance, not the later ORT benchmark environment.
- Runtime evidence is ORT 1.31.1 CPUExecutionProvider, FP32, sequential execution, all graph optimizations, inter-op 1 and OpenCV 1; intra-op auto (0) versus four is the only tested change. Shared demo wrapper defaults are not assumed identical to this harness.
- **All benchmark results are PC/Mac software execution baselines.** No final edge-board result is present. Historical 11-class CPU/RAM measurements stay separate from the new five-class data.
- The graph audit is not a Netron screenshot. No saved Netron inspection evidence was verified. The pipeline diagram is authored TikZ and can be reused; the remaining visual inspection is explicitly disclosed.
- FP16/INT8 conversion, real low-precision timing/file sizes, low-precision accuracy-drop evaluation, edge power/thermal and full camera-to-backend measurements remain incomplete.
- The four-thread change has identical paired predictions but no established reliable speed gain. Quality criteria remain proposed and unapproved.

## Recompute and audit

Run from `ce_project/`. The graph inspector needs `onnx`; consolidation uses the standard library. Do not rerun historical export scripts merely to write the chapter: exporting could replace the hashed artifacts.

```sh
python3 -m venv /private/tmp/ppe_ch4_audit
/private/tmp/ppe_ch4_audit/bin/python -m pip install onnx==1.23.2
/private/tmp/ppe_ch4_audit/bin/python scripts/week10/inspect_onnx.py
python3 scripts/week10/consolidate.py
python3 scripts/week10/build_pdf.py
```

The graph audit is a new structural check, not a new performance benchmark. Consolidation reconciles 1,269 raw timing records and their resource samples, compares current PT/ONNX hashes with the recorded measurements, verifies the frozen benchmark script hash and reconciles all 416 paired quality predictions. It generates the main speed/resource, block, recall, fidelity and historical tables. The original evaluator's seven regression checks are cited from its saved verification; this session does not claim they were rerun.

## Repeat performance measurements

Use a **fresh Python 3.14 environment**, not an assumed still-valid temporary environment. The old `/private/tmp/ppe_week7_9_env` directory remains but currently resolves to the global interpreter without its stored packages, so its existence alone does not prove it can reproduce the run. Python 3.15 was unsuitable for the attempted ORT install during this review; use the measured Python family and the supplied pins.

```sh
python3.14 -m venv /private/tmp/ppe_ch4_benchmark
/private/tmp/ppe_ch4_benchmark/bin/python -m pip install -r scripts/week7_9/requirements.txt
/private/tmp/ppe_ch4_benchmark/bin/python -u scripts/week7_9/benchmark.py --out experiments/week7_9/week10_repeat_01 --blocks 3 --warmup 20 --conf 0.17617617617617617 --iou 0.7
/private/tmp/ppe_ch4_benchmark/bin/python scripts/week7_9/test_evaluate.py
/private/tmp/ppe_ch4_benchmark/bin/python -u scripts/week7_9/evaluate.py --out experiments/week7_9/week10_quality_repeat_01
/private/tmp/ppe_ch4_benchmark/bin/python scripts/week7_9/summarize.py --out experiments/week7_9/week10_repeat_01 --quality experiments/week7_9/week10_quality_repeat_01/comparison.json
```

Requires the original models and frozen input datasets at repository-relative paths. The archive contains manifests/hashes and raw outputs, not the model binaries or research image corpus. Restore those inputs from the project/received handoff before repeating inference. The suite refuses an existing output directory; choose a new name for each repeat. The interrupted `mac_20261112` and `onnx_recall_20261112` directories are not valid completed runs.

## Raw evidence locations

1. `experiments/week7_9/mac_20261112_controlled/`: nine worker summaries, timing/resource/prediction JSONLs, stdout, protocol, input hashes, generated comparison and original verification.
2. `experiments/week7_9/onnx_recall_20261112_local/`: both worker outputs and predictions, 208-image manifest, comparison, protocol and verification.
3. `experiments/week6/week6_5class_full_20261105_local_rerun/`: conversion fidelity summaries and all 16 video frame logs, preserved with their historical settings.
4. `experiments/week4/` and `experiments/week5/results/`: earlier 11-class timing/resource evidence; published Week 4 isolated values are additionally preserved in the Drive excerpt.
5. `team_exchange/incoming/quoc_hao/week6_5class_full_20261105/*_cpu_benchmark.json`: teammate's 60-call historical timings, with incomplete provider/timing-boundary provenance.

The ZIP includes these selected records and the applicable scripts under their original relative paths, plus `MANIFEST.sha256` for integrity. Original data and logs are not rewritten. The local full record remains the source of truth if more than the chapter's selected evidence is needed.

## Recommended next edge configuration

First establish an on-device reference using **five-class YOLO11n ONNX, ORT CPUExecutionProvider, static 640×640, batch 1, FP32**, automatic intra-op threads, inter-op 1, confidence 0.17617617617617617 and NMS IoU 0.7. Select and record the actual board, OS and compatible ORT build. This recommendation is a test configuration, not hardware selection or deployment approval.

On a compatible Jetson, compare a TensorRT FP16 candidate against that board's FP32 baseline. On a Pi CPU path, investigate calibrated INT8 only with verified quantized-kernel support and measured benefit. Keep YOLO26n as a secondary performance candidate. Use the frozen calibration subset after domain review, and agree quality gates before accepting any new precision or runtime. No new precision conversion or long benchmark was needed to complete this report draft.
