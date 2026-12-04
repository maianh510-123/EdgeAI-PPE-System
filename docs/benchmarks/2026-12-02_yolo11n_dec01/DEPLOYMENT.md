# Phase 2 deployment plan

The **Jetson Orin Nano Super Developer Kit (8 GB)** is the planned primary target. The team has yet to receive the board. Phase 2 deployment feasibility is an estimate. The measured Mac CPU results provide a software baseline, and Jetson engine compatibility, throughput, latency, memory and power await on-device checks. The planned stack is **JetPack 6.2.3**, **Jetson Linux 36.5.2** and **TensorRT 10.3.0**. Verify the installed package versions before building. Follow NVIDIA’s board-specific installation procedure. The SD-card route starts with NVIDIA’s JetPack 6.2.1 image and upgrades to 6.2.3. [NVIDIA JetPack 6.2.3](https://developer.nvidia.com/embedded/jetpack-sdk-623)

## Check the board after arrival

Run on the Jetson from a dedicated output directory. Record the board model, OS, JetPack or L4T packages, TensorRT version, and power profile. Use the `trtexec` path reported by the installed package if it differs.

```sh
tr -d '\000' </proc/device-tree/model
printf '\n'
cat /etc/os-release
cat /etc/nv_tegra_release
dpkg-query -W nvidia-jetpack nvidia-l4t-core libnvinfer10
sudo nvpmodel -q
trtexec=/usr/src/tensorrt/bin/trtexec
"$trtexec" --help > trtexec-help.log
```

## Build and smoke-test the reference engine

Copy [the verified Phase 1 ONNX](../../../experiments/phase1/2026-12-02_yolo11n_dec01/yolo11n_dec01.onnx) to the board. Its input is `images`, FP32 `[1,3,640,640]`. Its output is `output0`, FP32 `[1,9,8400]`. Keep square letterboxing, RGB normalization, class-aware NMS, and coordinate restoration in the application. The engine can be built with the default FP32 mode and TF32 disabled. Use bash with `pipefail` so build or inference errors survive log capture. [NVIDIA trtexec guidance](https://docs.nvidia.com/tao/tao-toolkit/latest/text/trtexec_integration/index.html)

```bash
set -o pipefail
onnx=yolo11n_dec01.onnx
printf '%s  %s\n' 9ad78967ec9d1ef49841d9e9a16bd316a5c30468d627fb8ada20e1736bdf0da5 "$onnx" | sha256sum -c -
"$trtexec" --onnx="$onnx" --saveEngine=yolo11n_dec01_fp32.plan \
  --noTF32 --skipInference 2>&1 | tee fp32-build.log
"$trtexec" --loadEngine=yolo11n_dec01_fp32.plan \
  --warmUp=0 --duration=0 --iterations=1 --exportOutput=fp32-smoke.json \
  2>&1 | tee fp32-smoke.log
```

Confirm deserialization and one inference, then verify the binding names, shapes and finite output. Repeat with a known preprocessed image tensor via `--loadInputs=images:smoke_input.fp32` and check pre-NMS values and post-NMS detections against Mac ONNX Runtime on the exact same tensor. Record engine and input hashes, parser messages, output comparisons and the first camera frame used. Keep the original confidence `0.17617617617617617` and NMS IoU `0.7` for comparison.

## Compare FP16 and measure camera-to-alert

Build a separate FP16-enabled engine from the same ONNX. TensorRT may keep some layers at higher precision. Record parser/build logs and actual binding types for both engines.

```bash
"$trtexec" --onnx="$onnx" --saveEngine=yolo11n_dec01_fp16.plan \
  --fp16 --noTF32 --skipInference 2>&1 | tee fp16-build.log
"$trtexec" --loadEngine=yolo11n_dec01_fp16.plan \
  --warmUp=0 --duration=0 --iterations=1 --exportOutput=fp16-smoke.json \
  2>&1 | tee fp16-smoke.log
```

1. Compare the FP32 and FP16 engines on the same cached camera frames and the 208-image labeled split. Save unmatched detections and separate `no_helmet` and `no_vest` recall. Agree on per-class acceptance criteria before selecting FP16.
2. Run repeated engine-only and camera-to-alert tests for both precisions. Keep camera source, resolution and FPS, power profile, cooling, warm-up, duration, queue policy and thresholds fixed. Record temperature, sustained FPS, p50/p95 latency, dropped frames, memory and power where available.
3. Define camera-to-alert as frame capture to accepted alert. Use a monotonic clock on one host. For a separate receiver, record clock synchronization uncertainty or report producer-to-acknowledgment RTT separately. Split capture/decode, preprocessing, engine, NMS, event generation, queue and transport in the trace. Record the disposition of frames without alerts and sends without acknowledgments.

## Backup devices while the Jetson is pending

| Device | Status | Planned model path |
| --- | --- | --- |
| Jetson Orin Nano Super Developer Kit, 8 GB | Planned primary target, awaiting arrival | Use the static FP32 ONNX for the on-board TensorRT build. |
| Raspberry Pi 5, 8 GB | First proposed fallback if available | Reuse the FP32 ONNX and external postprocessing on an available ARM64 ONNX Runtime CPU build. |
| Raspberry Pi 5 with AI HAT+ 13 TOPS | Proposed accelerated backup | Calibrate and compile a Hailo-8L INT8 HEF, then check accuracy and runtime compatibility. |
| Original Jetson Nano | Borrow-only legacy option | Confirm exact board, JetPack and parser compatibility before planning a build. |

If a Raspberry Pi 5 is available first, verify that the CPU runtime loads the frozen ONNX and repeat the 141-image timing workload. Record it as a separate Raspberry Pi run. The accelerated route also needs calibration, a compatible HEF build and a labeled accuracy check. Device availability and performance remain open for all backups.

Use the team's device sheet for procurement context and verify prices and stock at purchase time. [Device lineup and pricing](https://docs.google.com/spreadsheets/d/1ks5WaHKA6TLGfHuNN7LqwDbEHFGMwAHrD81HTzTIQ58/edit?gid=0) · [Raspberry Pi AI HAT+ documentation](https://www.raspberrypi.com/documentation/accessories/ai-hat-plus.html)
