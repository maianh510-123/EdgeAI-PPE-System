"""Run the frozen Weeks 7–9 worker on explicitly selected YOLO11n exports."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

from scripts.week7_9 import benchmark as historical

ROOT = Path(__file__).resolve().parents[2]
HARNESS_SHA = "7c8f4310b08037b48503848b4ac70c87dba25de647ba86aa6893c6ec8c64ed34"
INPUTS = ROOT / "experiments/week7_9/mac_20261112_controlled/inputs.json"
INPUTS_SHA = "b3f79035431cd12220047aaca9e02038da0bc3a2c6ae567a3775a0957168ce7b"
PRIOR_ONNX = ROOT / "models/yolo11n/yolo11n_best.onnx"
PRIOR_ONNX_SHA = "352b16124f38dd09dd4bb97948a0f6c7517ec1bc8892b772860c5c466f376570"
PRIOR_PT_SHA = "06929aeb61052251dc9cf72e6499512bc9e39fddc5361331deddad862a6adc3c"
CASE = "yolo11n_fp32"
CONF, NMS_IOU, WARMUPS, BLOCKS = 0.17617617617617617, 0.7, 20, 3


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def require_hash(path, expected):
    digest = sha(path)
    if digest != expected:
        raise ValueError(f"Hash mismatch for {path}: {digest}")


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def rows(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream]


def checkpoint(out, role):
    if role == "prior":
        return PRIOR_ONNX, PRIOR_ONNX_SHA, PRIOR_PT_SHA
    meta = load(out / "export.json")
    return out / meta["onnx"], meta["onnx_sha256"], meta["checkpoint_sha256"]


def worker(out, role, block):
    model, model_hash, source_hash = checkpoint(out, role)
    pt = model.with_suffix(".pt")
    require_hash(model, model_hash)
    require_hash(pt, source_hash)
    dest = out / "benchmark" / role
    require_hash(dest / "inputs.json", INPUTS_SHA)
    print(f"Resolved {role}: {model} SHA-256={model_hash}", flush=True)
    # The original worker resolves models and datasets from its root. Supply a
    # temporary root with links to these exact inputs; the frozen worker keeps
    # its original section boundaries, providers, sampling and raw log format.
    with tempfile.TemporaryDirectory(prefix="ppe-phase1-bench-") as scratch:
        stage = Path(scratch)
        (stage / "datasets").symlink_to(ROOT / "datasets", target_is_directory=True)
        weights = stage / "models/yolo11n"
        weights.mkdir(parents=True)
        (weights / "yolo11n_best.onnx").symlink_to(model)
        (weights / "yolo11n_best.pt").symlink_to(pt)
        original_root = historical.ROOT
        try:
            historical.ROOT = stage
            historical.worker(SimpleNamespace(case=CASE, out=dest, block=block, warmup=WARMUPS,
                                              conf=CONF, iou=NMS_IOU))
        finally:
            historical.ROOT = original_root
    block_path = dest / f"{CASE}_block{block}.json"
    record = load(block_path)
    assert record["model_sha256"] == model_hash and record["pt_sha256"] == source_hash
    record["model"] = str(model.relative_to(ROOT))
    record["source_pt"] = str(pt.relative_to(ROOT))
    record["checkpoint_role"] = role
    record["launch_command"] = sys.orig_argv
    save(block_path, record)


def summarize(out):
    import numpy as np

    root = out / "benchmark"
    manifest_order = [item["path"] for item in load(INPUTS)]
    results = {}
    for role in ("dec01", "prior"):
        timings, rss, blocks = [], [], []
        for block in range(BLOCKS):
            stem = root / role / f"{CASE}_block{block}"
            block_info = load(stem.with_suffix(".json"))
            timing = rows(stem.parent / (stem.name + "_timings.jsonl"))
            resources = rows(stem.parent / (stem.name + "_resources.jsonl"))
            assert [row["image"] for row in timing] == manifest_order
            assert block_info["calls"] == len(timing) == 141 and block_info["warmups"] == WARMUPS
            assert block_info["provider"] == ["CPUExecutionProvider"]
            assert block_info["input_sha256"] == INPUTS_SHA
            assert block_info["model_sha256"] == checkpoint(out, role)[1]
            timings.extend(timing)
            rss.extend(row["rss_bytes"] for row in resources)
            blocks.append(block_info)
        wall = sum(row["wall_s"] for row in blocks)
        cpu = sum(row["process_cpu_s"] for row in blocks)
        inference = [row["inference_ms"] for row in timings]
        pipeline = [row["latency_ms"] for row in timings]
        results[role] = dict(
            blocks=BLOCKS, calls=len(timings), warmups_per_block=WARMUPS,
            inference_mean_ms=float(np.mean(inference)), inference_p95_ms=float(np.percentile(inference, 95)),
            pipeline_mean_ms=float(np.mean(pipeline)), pipeline_p95_ms=float(np.percentile(pipeline, 95)),
            measured_loop_fps=len(timings)/wall, pipeline_fps_from_mean_ms=1000/float(np.mean(pipeline)),
            measured_wall_s=wall, process_cpu_s=cpu, process_cpu_pct_one_core_is_100=100*cpu/wall,
            mean_rss_mib=float(np.mean(rss))/2**20, peak_rss_mib=max(rss)/2**20, rss_samples=len(rss),
            onnx_bytes=blocks[0]["model_bytes"], onnx_mib=blocks[0]["model_bytes"]/2**20,
            checkpoint_sha256=blocks[0]["pt_sha256"], onnx_sha256=blocks[0]["model_sha256"],
            block_pipeline_means_ms=[b["mean_ms"] for b in blocks],
            block_measured_loop_fps=[b["loop_fps"] for b in blocks],
            environment=blocks[0]["environment"])
    save(root / "summary.json", results)
    fields = [field for field, value in results["dec01"].items() if not isinstance(value, (list, dict))]
    with (root / "summary.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["checkpoint_role", *fields])
        writer.writeheader()
        for role, row in results.items():
            writer.writerow({"checkpoint_role": role, **{field: row[field] for field in fields}})
    print(json.dumps(results), flush=True)


def run(out):
    require_hash(Path(historical.__file__), HARNESS_SHA)
    require_hash(INPUTS, INPUTS_SHA)
    root = out / "benchmark"
    root.mkdir(exist_ok=False)
    selected = {}
    for role in ("dec01", "prior"):
        dest = root / role
        dest.mkdir()
        shutil.copyfile(INPUTS, dest / "inputs.json")
        path, digest, pt_digest = checkpoint(out, role)
        selected[role] = dict(path=str(path.relative_to(ROOT)), onnx_sha256=digest, pt_sha256=pt_digest)
    order = [("dec01", "prior"), ("prior", "dec01"), ("dec01", "prior")]
    save(root / "protocol.json", dict(
        caption="Mac CPU software execution baseline", command=sys.orig_argv,
        adapter_sha256=sha(Path(__file__)), frozen_worker_sha256=HARNESS_SHA, input_manifest_sha256=INPUTS_SHA,
        selected_models=selected, images_per_block=141, blocks_per_model=BLOCKS, warmups_per_worker=WARMUPS,
        run_order=order, batch=1, precision="FP32", confidence=CONF, nms_iou=NMS_IOU,
        intra_op_threads="automatic (0)", inter_op_threads=1, execution_mode="ORT_SEQUENTIAL",
        graph_optimization="ORT_ENABLE_ALL", provider="CPUExecutionProvider",
        timing="decoded BGR image to 640-space detections: letterbox/RGB/FP32, ORT call, class-aware NMS",
        excluded="file read/decode, setup, warm-up, logging, coordinate unscale, rendering, event and network work",
        aggregation="P95 pools calls; measured FPS is calls / loop wall time; CPU weighted by wall time; RSS pools 50 ms process samples",
        host=dict(platform=platform.platform(),
                  hardware=subprocess.check_output(["/usr/sbin/sysctl", "hw.model", "machdep.cpu.brand_string",
                                                    "hw.logicalcpu", "hw.physicalcpu", "hw.memsize"], text=True).strip(),
                  operating_system=subprocess.check_output(["/usr/bin/sw_vers"], text=True).strip(),
                  power_source=subprocess.check_output(["/usr/bin/pmset", "-g", "batt"], text=True).splitlines()[0])))
    for index, pair in enumerate(order):
        for role in pair:
            command = [sys.executable, "-u", "-m", "scripts.phase1.benchmark", "--out", str(out),
                       "--worker", role, "--block", str(index)]
            print(f"{role} block {index+1}/{BLOCKS}", flush=True)
            with (root / role / f"{CASE}_block{index}_stdout.log").open("x") as log:
                subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    summarize(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--worker", choices=("dec01", "prior"))
    parser.add_argument("--block", type=int, default=0)
    args = parser.parse_args()
    if args.worker:
        worker(args.out.resolve(), args.worker, args.block)
    else:
        run(args.out.resolve())


if __name__ == "__main__":
    main()
