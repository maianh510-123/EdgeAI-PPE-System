"""Freeze, export and compare the Dec 1 YOLO11n on the fixed 208-image split."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

import cv2
import numpy as np
import onnx
import onnxruntime as ort
import torch
from ultralytics import YOLO

from scripts.week7_9.evaluate import (
    CONF, NAMES, original_coordinates, postprocess, preprocess, read_pair, score,
)

ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT = Path("train_27_11_2026/best.pt")
COMMIT = "4895c9a"
PT_SHA = "d969b778df237198ee9d6408e3c1ad465d34c2388501462c130b07962320b5b4"
PACKAGE = ROOT / "team_exchange/incoming/quoc_hao/hao_week7_9_20261112/handoff"
EVAL_SHA = "279f607da5beca8368c1c836c43da09e9be06b5be0f24ad1150ff80cb5c52009"
INPUT_SHAPE, OUTPUT_SHAPE = [1, 3, 640, 640], [1, 9, 8400]
NMS_IOU, MATCH_IOU = 0.7, 0.5
CLASS_NAMES = dict(enumerate(NAMES))
EXPORT_SETTINGS = dict(format="onnx", imgsz=640, batch=1, dynamic=False, half=False,
                       nms=False, simplify=False, opset=17, device="cpu")


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def environment():
    packages = ("torch", "torchvision", "ultralytics", "onnx", "onnxruntime", "numpy",
                "opencv-python", "protobuf", "ml-dtypes", "psutil")
    return dict(python=sys.version, platform=platform.platform(),
                versions={name: importlib.metadata.version(name) for name in packages})


def cpu_session(path):
    ort.disable_telemetry_events()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 0
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
    assert session.get_providers() == ["CPUExecutionProvider"]
    assert ast.literal_eval(session.get_modelmeta().custom_metadata_map["names"]) == CLASS_NAMES
    in_tensor, = session.get_inputs()
    out_tensor, = session.get_outputs()
    assert in_tensor.shape == INPUT_SHAPE and in_tensor.type == "tensor(float)"
    assert out_tensor.shape == OUTPUT_SHAPE and out_tensor.type == "tensor(float)"
    return session


def tensor_info(tensor):
    kind = tensor.type.tensor_type
    return {"name": tensor.name, "dtype": onnx.TensorProto.DataType.Name(kind.elem_type),
            "shape": [d.dim_value if d.HasField("dim_value") else d.dim_param for d in kind.shape.dim]}


def export(out):
    out.mkdir(parents=True, exist_ok=False)
    source = ROOT / CHECKPOINT
    payload = source.read_bytes() if source.is_file() else b""
    provenance = "working tree"
    if hashlib.sha256(payload).hexdigest() != PT_SHA:
        payload = subprocess.check_output(["git", "cat-file", "blob", f"{COMMIT}:{CHECKPOINT}"], cwd=ROOT)
        provenance = f"local Git object at {COMMIT}"
    if hashlib.sha256(payload).hexdigest() != PT_SHA:
        raise ValueError("Checkpoint does not match the frozen SHA-256")
    frozen = out / "yolo11n_dec01.pt"
    frozen.write_bytes(payload)
    model = YOLO(str(frozen))
    assert model.names == CLASS_NAMES
    onnx_path = Path(model.export(**EXPORT_SETTINGS)).resolve()
    assert onnx_path == frozen.with_suffix(".onnx")
    assert sha(frozen) == PT_SHA

    graph = onnx.load(str(onnx_path))
    onnx.checker.check_model(graph, full_check=True)
    operators = Counter(node.op_type for node in graph.graph.node)
    assert "NonMaxSuppression" not in operators
    input_info = [tensor_info(t) for t in graph.graph.input]
    output_info = [tensor_info(t) for t in graph.graph.output]
    assert len(input_info) == len(output_info) == 1
    assert input_info[0]["shape"] == INPUT_SHAPE and input_info[0]["dtype"] == "FLOAT"
    assert output_info[0]["shape"] == OUTPUT_SHAPE and output_info[0]["dtype"] == "FLOAT"
    initializer_types = Counter(onnx.TensorProto.DataType.Name(t.data_type) for t in graph.graph.initializer)
    assert "FLOAT16" not in initializer_types and "BFLOAT16" not in initializer_types
    session = cpu_session(onnx_path)
    raw, = session.run(None, {input_info[0]["name"]: np.zeros(INPUT_SHAPE, dtype=np.float32)})
    assert list(raw.shape) == OUTPUT_SHAPE and raw.dtype == np.float32 and np.isfinite(raw).all()

    metadata = dict(
        command=sys.orig_argv, script_sha256=sha(Path(__file__)), source=str(CHECKPOINT), source_commit=COMMIT,
        source_provenance=provenance, checkpoint_bytes=frozen.stat().st_size, checkpoint_sha256=sha(frozen),
        frozen_checkpoint=frozen.name, onnx=onnx_path.name, onnx_sha256=sha(onnx_path),
        onnx_bytes=onnx_path.stat().st_size, ir_version=graph.ir_version,
        opsets=[{"domain": spec.domain or "ai.onnx", "version": spec.version} for spec in graph.opset_import],
        inputs=input_info, outputs=output_info, nodes=len(graph.graph.node), operators=dict(operators),
        initializer_types=dict(initializer_types), class_names=CLASS_NAMES, export_settings=EXPORT_SETTINGS,
        onnx_checker="passed (full_check=True)", cpu_smoke={"provider": session.get_providers(), "finite": True},
        environment=environment(), recorded_utc=datetime.now(timezone.utc).isoformat())
    save(out / "export.json", metadata)
    print(json.dumps(metadata), flush=True)


def label_metrics(counts):
    for row in counts.values():
        row["positives"] = row["tp"] + row["fn"]
        row["recall"] = row["tp"] / row["positives"] if row["positives"] else None
    return counts


def parity(out):
    info = json.loads((out / "export.json").read_text())
    frozen = out / info["frozen_checkpoint"]
    onnx_path = out / info["onnx"]
    if sha(frozen) != PT_SHA or sha(onnx_path) != info["onnx_sha256"]:
        raise ValueError("Frozen checkpoint/export hash mismatch")
    manifest_path = PACKAGE / "evaluation_manifest.json"
    if sha(manifest_path) != EVAL_SHA:
        raise ValueError("Evaluation manifest hash mismatch")
    manifest = json.loads(manifest_path.read_text())
    assert len(manifest) == 208
    (out / manifest_path.name).write_bytes(manifest_path.read_bytes())

    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    model = YOLO(str(frozen))
    assert model.names == CLASS_NAMES
    native = model.model.cpu().float().fuse(verbose=False).eval()
    session = cpu_session(onnx_path)
    input_name = session.get_inputs()[0].name
    detections = {name: Counter() for name in ("pytorch", "onnxruntime")}
    totals = {backend: {name: {"tp": 0, "fp": 0, "fn": 0} for name in NAMES} for backend in detections}
    overlaps, confidence_deltas, mismatches = [], [], []
    raw_coordinate_delta, raw_score_delta = 0.0, 0.0
    affected_images = mismatched_label_assignments = 0
    per_image = out / "parity_predictions.jsonl"
    with per_image.open("x") as stream, torch.inference_mode():
        for index, row in enumerate(manifest, 1):
            image, labels = read_pair(PACKAGE, row)
            tensor, ratio, padding = preprocess(image)
            result = native(torch.from_numpy(tensor))
            pt_raw = (result[0] if isinstance(result, tuple) else result).numpy()
            ort_raw, = session.run(None, {input_name: tensor})
            assert pt_raw.shape == ort_raw.shape == tuple(OUTPUT_SHAPE)
            assert np.isfinite(pt_raw).all() and np.isfinite(ort_raw).all()
            raw_delta = np.abs(pt_raw - ort_raw)
            raw_coordinate_delta = max(raw_coordinate_delta, float(raw_delta[:, :4].max()))
            raw_score_delta = max(raw_score_delta, float(raw_delta[:, 4:].max()))

            height, width = image.shape[:2]
            predictions, label_matches = {}, {}
            for backend, raw in (("pytorch", pt_raw), ("onnxruntime", ort_raw)):
                decoded = postprocess(raw, CONF, NMS_IOU)
                boxes = original_coordinates(decoded, ratio, padding, width, height)
                predictions[backend] = boxes
                detections[backend].update(NAMES[box["class_id"]] for box in boxes)
                counts, label_matches[backend] = score(labels, boxes, MATCH_IOU)
                for name in NAMES:
                    for key in counts[name]:
                        totals[backend][name][key] += counts[name][key]
            pt, ort_boxes = predictions["pytorch"], predictions["onnxruntime"]
            _, pairs = score(pt, ort_boxes, MATCH_IOU)
            matched_pt, matched_ort = set(), set()
            for pair in pairs:
                i, j = pair["label_index"], pair["prediction_index"]
                matched_pt.add(i)
                matched_ort.add(j)
                delta = abs(pt[i]["confidence"] - ort_boxes[j]["confidence"])
                pair["absolute_confidence_difference"] = delta
                confidence_deltas.append(delta)
                overlaps.append(pair["iou"])
            unmatched = {
                "pytorch": sorted(set(range(len(pt))) - matched_pt),
                "onnxruntime": sorted(set(range(len(ort_boxes))) - matched_ort),
            }
            gt_agrees = ({m["label_index"] for m in label_matches["pytorch"]} ==
                         {m["label_index"] for m in label_matches["onnxruntime"]})
            mismatched_label_assignments += not gt_agrees
            has_unmatched = any(unmatched.values())
            affected_images += has_unmatched
            record = dict(image=row["package_image"], image_sha256=row["image_sha256"],
                          label_sha256=row["label_sha256"], size=[width, height], labels=labels,
                          predictions=predictions, matches=pairs, unmatched=unmatched, label_matches=label_matches,
                          max_raw_box_delta=float(raw_delta[:, :4].max()),
                          max_raw_score_delta=float(raw_delta[:, 4:].max()))
            if has_unmatched or not gt_agrees or any(p["iou"] < .99 or p["absolute_confidence_difference"] > .0001 for p in pairs):
                record["matched_label_indices_equal"] = gt_agrees
                mismatches.append(record)
            stream.write(json.dumps(record, allow_nan=False) + "\n")
            if index % 25 == 0 or index == len(manifest):
                print(f"Parity {index}/{len(manifest)}", flush=True)

    detection_counts = {backend: dict(sorted(counts.items())) for backend, counts in detections.items()}
    detection_totals = {backend: counts.total() for backend, counts in detections.items()}
    result = dict(
        command=sys.orig_argv, script_sha256=sha(Path(__file__)),
        evaluator_sha256=sha(ROOT / "scripts/week7_9/evaluate.py"),
        checkpoint_sha256=PT_SHA, onnx_sha256=sha(onnx_path), manifest_sha256=EVAL_SHA,
        images=len(manifest), class_names=CLASS_NAMES, confidence=CONF, nms_iou=NMS_IOU, max_det=300,
        box_match_iou=MATCH_IOU,
        matching="same-class greedy one-to-one in descending (IoU, first index, second index) order",
        coordinates="square 640 RGB NCHW FP32 letterbox fill 114; shared NMS; invert actual left/top padding and clip to original image",
        torch_threads=4, ort_intra_op_threads="automatic", ort_inter_op_threads=1,
        environment=environment(), detection_counts=detection_counts, detection_totals=detection_totals,
        matched_boxes=len(overlaps), unmatched_boxes={backend: count-len(overlaps)
                                                        for backend, count in detection_totals.items()},
        images_with_unmatched=affected_images, images_with_disagreeing_matched_labels=mismatched_label_assignments,
        matched_iou=dict(min=min(overlaps), mean=float(np.mean(overlaps))),
        absolute_confidence_difference=dict(mean=float(np.mean(confidence_deltas)), max=max(confidence_deltas)),
        raw_output_max_delta=dict(box_coordinates=raw_coordinate_delta, class_scores=raw_score_delta),
        label_metrics={backend: label_metrics(counts) for backend, counts in totals.items()},
        provisional_engineering_check="zero unmatched detections, same matched label indices, minimum matched IoU >= 0.99 and max confidence delta <= 0.0001",
        provisional_check_passed=not mismatches, flagged_images=len(mismatches), predictions_sha256=sha(per_image))
    save(out / "parity.json", result)
    save(out / "parity_flagged_images.json", mismatches)
    print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("export", "parity"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    action = export if args.action == "export" else parity
    action(args.out.resolve())


if __name__ == "__main__":
    main()
