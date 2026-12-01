"""Export the selected local checkpoints to FP32 ONNX for Week 6 tests."""
import argparse
import hashlib
import json
from pathlib import Path

import onnx
import onnxruntime as ort
from ultralytics import YOLO

from model_paths import MODEL_NAMES, MODEL_SETS, model_paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-set", choices=MODEL_SETS, default="week6-5class")
    parser.add_argument("--models", nargs="+", choices=MODEL_NAMES, default=list(MODEL_NAMES))
    args = parser.parse_args()
    for name in args.models:
        pt, destination = model_paths(args.model_set)[name]
        if not pt.is_file():
            parser.error(f"Missing checkpoint: {pt}")
        model = YOLO(str(pt))
        exported = model.export(format="onnx", imgsz=640, batch=1, dynamic=False,
                                simplify=False, device="cpu", half=False, nms=None)
        if destination.resolve() != Path(exported).resolve():
            raise RuntimeError(f"Unexpected export destination: {exported}")
        onnx.checker.check_model(onnx.load(str(destination)))
        session = ort.InferenceSession(str(destination), providers=["CPUExecutionProvider"])
        assert session.get_inputs()[0].type == "tensor(float)"
        metadata = {
            "model_set": args.model_set, "class_names": model.names,
            "source_pt": str(pt), "onnx_file": str(destination),
            "pt_sha256": hashlib.sha256(pt.read_bytes()).hexdigest(),
            "onnx_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
            "input_shape": session.get_inputs()[0].shape,
            "precision": "FP32", "imgsz": 640, "nms_export_setting": None,
        }
        destination.with_suffix(".export_info.json").write_text(json.dumps(metadata, indent=2) + "\n")
        print(f"Verified {name}: {destination}", flush=True)


if __name__ == "__main__":
    main()
