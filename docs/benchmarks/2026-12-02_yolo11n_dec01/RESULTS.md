# Week 10 PPE technical handoff for December 2

The December 1 five-class YOLO11n checkpoint from commit `4895c9a` was frozen, exported, tested against PyTorch on 208 labeled images, and measured on a Mac CPU. The ONNX passed the checker and CPU smoke test. The two backends matched on 1,018 detections. One additional ONNX prediction at the confidence threshold leaves exact detection parity open under the provisional check. The two violation recall results are identical. [Raw run](../../../experiments/phase1/2026-12-02_yolo11n_dec01/) · [Phase 2 deployment plan](DEPLOYMENT.md)

## Frozen checkpoint and export

| Field | Recorded value |
| --- | --- |
| Source | `train_27_11_2026/best.pt` and local Git object from `4895c9a`, both verified |
| PyTorch SHA-256 | `d969b778df237198ee9d6408e3c1ad465d34c2388501462c130b07962320b5b4` |
| ONNX SHA-256 | `9ad78967ec9d1ef49841d9e9a16bd316a5c30468d627fb8ada20e1736bdf0da5` |
| ONNX file | 10,568,354 bytes, 10.079 MiB, ONNX IR 8, actual `ai.onnx` opset 17 |
| Input and output | `images` FP32 `[1,3,640,640]` and `output0` FP32 `[1,9,8400]` |
| Class order | `helmet`, `no_helmet`, `person`, `vest`, `no_vest` |
| Graph and smoke | 355 nodes, FP32 initializers, external NMS, full ONNX checker pass, finite output on `CPUExecutionProvider` |
| Export environment | Python 3.12.16, Ultralytics 8.4.170, PyTorch 2.15.0, ONNX 1.23.2, ONNX Runtime 1.31.1 |

The export used batch 1 at 640 × 640 with static shapes, FP32, simplification disabled, and NMS disabled in the graph. Netron 9.3.8 opened the exact ONNX and showed the `images` input, opset 17 and the five class names. [Export metadata](../../../experiments/phase1/2026-12-02_yolo11n_dec01/export.json) · [ONNX file](../../../experiments/phase1/2026-12-02_yolo11n_dec01/yolo11n_dec01.onnx) · [Netron inspection](../../../experiments/phase1/2026-12-02_yolo11n_dec01/netron_inspection.png)

## PyTorch and ONNX Runtime on 208 images

All image and label hashes were checked against the frozen handoff manifest, and both backends received the same tensors in manifest order. We used square 640 × 640 letterboxing with fill 114, RGB FP32 / 255, confidence `> 0.17617617617617617`, class-aware NMS at IoU 0.7 and a cap of 300 boxes. Detections were mapped back using the actual letterbox offsets and clipped to original image bounds. Prediction-to-prediction and label-to-prediction matches were greedy one-to-one by descending IoU within the same class at IoU ≥ 0.5.

| Result | PyTorch | ONNX Runtime |
| --- | ---: | ---: |
| Total predictions | 1,018 | 1,019 |
| `helmet` | 220 | 220 |
| `no_helmet` | 126 | 127 |
| `person` | 335 | 335 |
| `vest` | 191 | 191 |
| `no_vest` | 146 | 146 |
| Unmatched predictions | 0 | 1 |
| `no_helmet` recall | 3/49 (6.12%) | 3/49 (6.12%) |
| `no_vest` recall | 40/58 (68.97%) | 40/58 (68.97%) |

For the 1,018 matched boxes, mean IoU was 0.99999929 and minimum IoU was 0.99999288. The mean and maximum absolute confidence differences were 5.32 × 10⁻⁷ and 5.04 × 10⁻⁶. The two backends matched the same ground-truth label indices on every image.

The exception was `val__image1369.jpg`. The same raw `no_helmet` candidate scored 0.176174775 in PyTorch and 0.176176190 in ONNX Runtime, which put the two scores on opposite sides of the fixed confidence threshold. The extra ONNX box had best same-class label IoU 0.134, so it was counted as a false positive. On this image, diagnostic thresholds just below both scores or just above both scores restored full pair agreement. The primary threshold stayed fixed.

The provisional strict check requires zero unmatched predictions, equal matched label indices, minimum matched IoU ≥ 0.99 and maximum confidence difference ≤ 0.0001. This run missed the first condition. Both recall changes were 0.00 percentage points, meeting Hào’s proposed zero-drop recall check. Team acceptance is pending, and the older evaluation labels have known annotation issues. The November 27 comparison used different weights. [Parity summary](../../../experiments/phase1/2026-12-02_yolo11n_dec01/parity.json) · [Per-image predictions and matches](../../../experiments/phase1/2026-12-02_yolo11n_dec01/parity_predictions.jsonl) · [Threshold diagnosis](../../../experiments/phase1/2026-12-02_yolo11n_dec01/parity_diagnosis.json)

## Mac CPU software execution baseline

Measured on a MacBook Air `MacBookAir10,1`, Apple M1, eight logical CPUs and 8 GiB RAM, macOS 27.2.1 (26B131), AC power. Both models used ONNX Runtime 1.31.1 on `CPUExecutionProvider`, FP32 batch 1, automatic intra-op threads, one inter-op thread, sequential execution, full graph optimization and one OpenCV thread. The unchanged historical worker verified the same ordered 141-image source manifest by hash for each worker. Each model had three fresh-process blocks of 20 warm-ups and 141 measured calls, for 423 measured calls per model. Block order was December/prior, prior/December, December/prior.

| Metric | December 1 ONNX | Prior Week 6 YOLO11n ONNX, rerun |
| --- | ---: | ---: |
| Inference mean / P95, ms | 54.70 / 92.75 | 50.56 / 67.78 |
| Pipeline mean / P95, ms | 57.07 / 94.87 | 52.64 / 71.55 |
| Measured loop FPS | 17.52 | 18.99 |
| Process CPU, % of one core | 341.24 | 370.78 |
| Process RSS mean / peak, MiB | 181.79 / 364.33 | 182.19 / 280.75 |
| ONNX size, MiB | 10.079 | 10.079 |

Inference measures the ONNX Runtime call. Pipeline measures decoded BGR image to letterbox and normalization, inference, and external postprocessing at 640-space coordinates. Decode, session load, warm-up, logging, coordinate unscale, rendering, camera and alert delivery are outside timing. P95 pools calls, measured FPS divides calls by timed loop wall time, CPU uses process CPU time over wall time, and RSS includes the decoded image corpus.

The December run’s mean pipeline time was 8.4% higher in this paired rerun. Its block means were 50.39, 46.98 and 73.83 ms, compared with 58.15, 47.41 and 52.37 ms for the prior ONNX. The gap changed direction across blocks, so the aggregate does not establish a repeatable checkpoint effect. [Summary CSV](../../../experiments/phase1/2026-12-02_yolo11n_dec01/benchmark/summary.csv) · [Benchmark protocol and exact hashes](../../../experiments/phase1/2026-12-02_yolo11n_dec01/benchmark/protocol.json) · [Raw timing, RSS and worker logs](../../../experiments/phase1/2026-12-02_yolo11n_dec01/benchmark/)

## Commands

The recorded commands ran at the repository root with the Python 3.12 venv below. On a repeat, create a fresh venv from the recorded dependency list if needed and set `run` to a new output directory. [Dependency list](../../../experiments/phase1/2026-12-02_yolo11n_dec01/requirements-frozen.txt)

```sh
ppe_env=/private/tmp/ppe-dec02-rowan.dzhd5V
run=experiments/phase1/2026-12-02_yolo11n_dec01
export YOLO_CONFIG_DIR="$ppe_env/config" MPLCONFIGDIR="$ppe_env/matplotlib"
export YOLO_AUTOINSTALL=false PYTHONDONTWRITEBYTECODE=1
"$ppe_env/venv/bin/python" -u -m scripts.phase1.yolo11n export --out "$run"
"$ppe_env/venv/bin/python" -u -m scripts.phase1.yolo11n parity --out "$run"
"$ppe_env/venv/bin/python" -u -m scripts.phase1.benchmark --out "$run"
"$ppe_env/venv/bin/python" -u -m scripts.phase1.diagnose --out "$run"
```

## Pending

- Confirm the team’s parity and separate violation recall criteria, and review the low `no_helmet` recall against adjudicated labels.
- The Orin Nano Super has yet to arrive. Phase 2 deployment feasibility remains an estimate. When the board is available, verify JetPack and TensorRT, build and smoke-test both engines, and measure camera-to-alert performance. The Raspberry Pi 5 (8 GB) CPU path is the first proposed fallback. The Pi 5 with AI HAT+ and a borrowed original Jetson Nano remain conditional options. [Deployment checklist](DEPLOYMENT.md)
