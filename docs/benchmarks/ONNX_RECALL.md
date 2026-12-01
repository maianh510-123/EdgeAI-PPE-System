# Run the paired ONNX recall test

Run from `ce_project`. This tests the original YOLO11n ONNX FP32 baseline against the four-thread ONNX Runtime candidate on Hào's frozen 208-image evaluation split. It does not repeat the speed/resource benchmark or modify the received package.

## Environment

The same temporary environment as the recorded speed benchmark is used:

```sh
python3.14 -m venv /private/tmp/ppe_week7_9_env
/private/tmp/ppe_week7_9_env/bin/python -m pip install -r scripts/week7_9/requirements.txt
```

Skip environment creation/installation if that environment already exists and has the pinned dependencies.

## Check the evaluator

```sh
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/test_evaluate.py
```

The seven regression checks cover tensor/NMS parity with the recorded speed pipeline, class-aware suppression, original-image coordinates/clipping, one-to-one class matching, inclusive matching IoU and label validation.

## Run

```sh
/private/tmp/ppe_week7_9_env/bin/python -u scripts/week7_9/evaluate.py --out experiments/week7_9/onnx_recall_20261112_local
```

For another run, use a new output directory, such as `experiments/week7_9/onnx_recall_repeat_01`. The script refuses to overwrite an existing run. `--package` and `--model` override the default handoff and active ONNX file if needed. Keep the model/evaluation manifest fixed for a valid comparison.

The default inputs are:

- Package: `team_exchange/incoming/quoc_hao/hao_week7_9_20261112/handoff/`
- Manifest: `evaluation_manifest.json` in that package
- Model: `models/yolo11n/yolo11n_best.onnx`

Before inference, the script checks all image and label hashes, parses the five-class labels, checks decoded dimensions and the manifest count, verifies the active ONNX export hash and its PT source against the received configuration. It expects 49 no_helmet and 58 no_vest annotations. Eight IO workers verify data; model inference runs sequentially in two fresh processes. Verified original encoded bytes are staged in a temporary local cache to avoid repeated cloud-backed reads; each worker hashes those byte-identical copies again before decoding. No image or label content is changed. The cache path is recorded in protocol.json.

## Frozen settings

FP32, CPUExecutionProvider, batch 1, square 640 letterbox, confidence 0.17617617617617617, class-aware NMS IoU 0.7, max 300 detections, OpenCV threads 1, sequential ORT execution, all graph optimizations and inter-op threads 1. Baseline intra-op threads are automatic (0), candidate threads are four.

Tensor preparation and NMS match the speed harness. Evaluation maps boxes back to original image coordinates by subtracting the rounded left/top letterbox border, dividing by the isotropic gain and clipping to the image. Matching uses same-class, global descending-IoU greedy one-to-one assignment at IoU ≥ 0.5, with descending label/prediction indices breaking ties as in Hào's screening code. Recall = TP/(TP+FN); zero-positive classes are undefined. Recall change in percentage points = 100 × (candidate − baseline).

## Outputs

- `experiments/week7_9/<run>/protocol.json`: model/manifest/script hashes, exact invocation and settings.
- `evaluation_manifest.json`: frozen manifest copy.
- `baseline_auto_predictions.jsonl`, `candidate_threads4_predictions.jsonl`: every image's predictions, labels, match pairs and class TP/FP/FN.
- `baseline_auto.json`, `candidate_threads4.json`: class metrics, environment versions and prediction hashes.
- `*_stdout.log`: each worker's execution output.
- `comparison.json`: paired violation recall and percentage-point changes.
- `docs/benchmarks/<run>/RESULTS.md`, `recall.tex`: review table and LaTeX-ready quality supplement. `--docs-out` can override that review directory.

Keep the original speed table and this quality table together in the final report. The 141-image speed workload and 208-image labeled split have different purposes; each comparison uses identical inputs within its own workload.

After the evaluation completes, update the combined Weeks 7–9 tables and LaTeX without rerunning the speed benchmark:

```sh
/private/tmp/ppe_week7_9_env/bin/python scripts/week7_9/summarize.py --out experiments/week7_9/mac_20261112_controlled --quality experiments/week7_9/onnx_recall_20261112_local/comparison.json
```

This writes the combined report under `docs/benchmarks/mac_20261112_controlled/`. Keep `--quality` when regenerating this final report so the measured recall rows are included. The summarizer verifies the checkpoint, confidence, NMS and thread configuration against the speed protocol before combining them.

Hào's zero-recall-drop limits are still proposed, so the team acceptance decision remains pending even after recall is measured. Existing labels have known errors and the test split has previously been inspected. Results describe regression against those research labels on the Mac, not independent ground-truth validation or chosen-edge-device performance. The earlier speed test did not establish a reliable benefit from explicit four-thread execution.
