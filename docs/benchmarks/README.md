# Weeks 7–9 benchmark

Start with [opening instructions and ChatGPT report handoff](CHATGPT_REPORT_HANDOFF.md) to review completed work or finish the team report. It includes the measured tables, methods, limitations and a copy-ready prompt.

For the labeled before/after test, use [paired ONNX recall instructions](ONNX_RECALL.md). This adds the 208-image quality evaluation to the existing speed results without repeating the speed benchmark.

Run from the existing `ce_project` workspace. Completed review documents: `docs/benchmarks/mac_20261112_controlled/RESULTS.md`, with `EVIDENCE.md` and `writeup.tex` alongside it. Raw measurements remain in `experiments/week7_9/mac_20261112_controlled/`. Old document paths in that experiment folder are compatibility symlinks. No existing model or wrapper is changed.

## Reproduce

Python 3.14 on macOS arm64 was used. A temporary environment avoids cloud-offloaded files in the workspace environment. If the measured temporary environment still exists, use it directly. Otherwise:

```sh
python3.14 -m venv /private/tmp/ppe_week7_9_env
/private/tmp/ppe_week7_9_env/bin/python -m pip install -r scripts/week7_9/requirements.txt
```

The exact completed commands were:

```sh
/private/tmp/ppe_week7_9_env/bin/python -u scripts/week7_9/benchmark.py --out experiments/week7_9/mac_20261112_controlled
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/summarize.py --out experiments/week7_9/mac_20261112_controlled
```

For a repeat, choose a **new** output directory, for example:

```sh
/private/tmp/ppe_week7_9_env/bin/python -u scripts/week7_9/benchmark.py --out experiments/week7_9/mac_repeat_01 --blocks 3 --warmup 20 --conf 0.17617617617617617 --iou 0.7
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/summarize.py --out experiments/week7_9/mac_repeat_01
```

The suite refuses to overwrite an existing result directory. It executes nine workers sequentially, rotating case order in a three-block Latin square. Each fresh worker uses the same 141 sorted images and 20 warm-ups, CPUExecutionProvider and FP32. It saves runtime/version metadata and verifies input/model hashes and class mapping. The baseline uses automatic intra-op threading; the sole candidate explicitly sets four. Read `protocol.json` for the measured/excluded operations. Keep other CPU-heavy work idle while collecting timings.

## Files

- `inputs.json`: all 141 input paths and SHA-256 hashes. Images are a speed workload only; the original 11-class labels are not used.
- `protocol.json`: exact invocation, script hash, settings and order.
- `*_blockN.json`: measured summaries, checkpoint hashes, timing settings and host/software metadata.
- `*_timings.jsonl`: 141 per-image preprocessing, ORT inference, postprocessing and pipeline timing records per block.
- `*_resources.jsonl`: raw timestamped RSS samples every 50 ms; process CPU seconds and wall time appear in the block summary.
- `*_predictions.jsonl`: confidence-filtered detections at 640×640 letterbox coordinates, saved after timing.
- `*_stdout.log`: worker stdout/stderr.
- `summary.json`, `comparison.csv` in the experiment folder: generated tables, block values, unlabeled output check and pending quality fields.
- `RESULTS.md`, `writeup.tex` under `docs/benchmarks/<run-name>/`: generated human-readable tables and report. `summarize.py --docs-out PATH` can explicitly select a different review directory. `EVIDENCE.md` is a manually maintained audit for the completed run, not generated evidence for a new run.

Aggregate P95 pools all call latencies, CPU is weighted by block wall time, and RSS mean pools raw samples. CPU 100% means one logical core. RSS includes runtime/model and all decoded input images; it is not an incremental model-memory measurement. File size uses MiB.

The original demo remains unchanged. The small measured candidate difference does not establish a reliable benefit under the observed between-block drift. The labeled paired evaluation is now complete: both classes have 0.00 percentage-point recall change; see `ONNX_RECALL.md` and `onnx_recall_20261112_local/RESULTS.md`. Quality approval remains pending the team's agreement on separate recall-drop limits for `no_helmet` and `no_vest`. These measurements do not establish edge-device performance.
