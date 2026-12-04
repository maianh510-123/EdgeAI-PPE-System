"""Trace a PyTorch/ORT detection mismatch to its raw head coordinates and scores."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np
import torch
from ultralytics import YOLO

from scripts.phase1.yolo11n import PACKAGE, PT_SHA, cpu_session, save, sha
from scripts.week7_9.evaluate import (
    CONF, box_iou, original_coordinates, postprocess, preprocess, read_pair, score,
)

NMS_IOU = 0.7


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out.resolve()
    meta = json.loads((out / "export.json").read_text())
    frozen, onnx_path = out / meta["frozen_checkpoint"], out / meta["onnx"]
    assert sha(frozen) == PT_SHA and sha(onnx_path) == meta["onnx_sha256"]
    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    native = YOLO(str(frozen)).model.cpu().float().fuse(verbose=False).eval()
    session = cpu_session(onnx_path)
    manifest = {row["package_image"]: row for row in json.loads((out / "evaluation_manifest.json").read_text())}
    reviewed = []
    for row in json.loads((out / "parity_flagged_images.json").read_text()):
        image, labels = read_pair(PACKAGE, manifest[row["image"]])
        tensor, ratio, padding = preprocess(image)
        height, width = image.shape[:2]
        with torch.inference_mode():
            value = native(torch.from_numpy(tensor))
            pytorch = (value[0] if isinstance(value, tuple) else value).numpy()
        onnxruntime, = session.run(None, {session.get_inputs()[0].name: tensor})
        raws = {"pytorch": pytorch, "onnxruntime": onnxruntime}

        def boxes_at(raw, conf):
            return original_coordinates(postprocess(raw, conf, NMS_IOU), ratio, padding, width, height)

        for backend, indices in row["unmatched"].items():
            for index in indices:
                box = row["predictions"][backend][index]
                candidates = raws[backend][0].T
                candidate_ids = np.flatnonzero(candidates[:, 4 + box["class_id"]] == np.float32(box["confidence"]))
                for anchor in candidate_ids:
                    candidate = candidates[anchor]
                    rect = candidate[:4].copy()
                    rect[:2] -= rect[2:] / 2
                    rect[2:] += rect[:2]
                    packed = np.array([*rect, box["confidence"], box["class_id"]], dtype=np.float32)
                    if np.allclose(original_coordinates(packed[None], ratio, padding, width, height)[0]["bbox"],
                                   box["bbox"], rtol=0, atol=1e-6):
                        break
                else:
                    raise ValueError(f"No exact raw anchor found for {row['image']} {backend}[{index}]")

                values = {name: float(raw[0, 4 + box["class_id"], anchor]) for name, raw in raws.items()}
                experiments = []
                for value in (min(values.values()) - 0.00001, CONF, max(values.values()) + 0.00001):
                    pt, ort = (boxes_at(raw, value) for raw in raws.values())
                    _, pairs = score(pt, ort, 0.5)
                    experiments.append(dict(confidence=value, counts=[len(pt), len(ort)], matched=len(pairs),
                                            unmatched=[len(pt)-len(pairs), len(ort)-len(pairs)]))
                reviewed.append(dict(
                    image=row["image"], source_backend=backend, raw_anchor=int(anchor), extra_detection=box,
                    scores=values, differences_from_nominal_threshold={key: value-CONF for key, value in values.items()},
                    float32_comparison_threshold=float(np.float32(CONF)),
                    top_class_by_backend={key: int(np.argmax(raw[0, 4:, anchor])) for key, raw in raws.items()},
                    best_same_class_label_iou=max((box_iou(box["bbox"], gt["bbox"]) for gt in labels
                                                   if gt["class_id"] == box["class_id"]), default=None),
                    threshold_sensitivity=experiments,
                ))
    result = dict(command=sys.orig_argv, default_confidence=CONF, diagnostic_only=True, mismatches=reviewed)
    save(out / "parity_diagnosis.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
