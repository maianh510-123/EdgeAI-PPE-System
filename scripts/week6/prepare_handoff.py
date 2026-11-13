"""Package the completed five-class rerun for Mai Anh's compliance integration."""
import hashlib
import importlib.metadata
import json
import shutil
import sys
from pathlib import Path

from model_paths import ROOT, RUN, model_paths, output_root

sys.path.insert(0, str(ROOT / "src"))
from inference.compliance_adapter import normalize_prediction


def main():
    rerun = output_root("week6-5class")
    video_dir = rerun / "video_results"
    video_summary = json.loads((video_dir / "video_summary.json").read_text())
    results = video_summary["results"]
    expected = {(f"{model}_{backend}", video.name)
                for model in model_paths() for backend in ("pt", "onnx")
                for video in (ROOT / "datasets/test_videos").iterdir()
                if video.suffix.lower() in {".mp4", ".mov", ".avi", ".mkv", ".m4v"}}
    if len(results) != 16 or {(r["model"], r["video"]) for r in results} != expected:
        raise ValueError("Expected exactly 16 distinct model/backend/video runs")
    if any(r["status"] != "ok" for r in results):
        raise ValueError("Video rerun contains failures")
    for item in results:
        source = video_dir / item["model"] / (Path(item["video"]).stem + "_frames.jsonl")
        frames = [json.loads(line) for line in source.read_text().splitlines()]
        if len(frames) != item["sampled_frames"] or not frames:
            raise ValueError(f"Incomplete frame outputs: {source}")
        if any(frame["video"] != item["video"] for frame in frames):
            raise ValueError(f"Video metadata mismatch: {source}")
    consistency = rerun / "dataset_comparison/combined_summary.json"
    report = json.loads(consistency.read_text())
    if len(report["model_summaries"]) != 2 or any(
        r["images_processed"] != 141 or r["unmatched_pytorch"] or r["unmatched_onnx"]
        for r in report["model_summaries"]
    ):
        raise ValueError("141-image backend agreement check did not pass")

    dest = ROOT / "team_exchange/outgoing/mai_anh/handoff_to_maianh" / RUN
    if dest.exists():
        raise FileExistsError(f"Handoff exists; preserve or move it before rebuilding: {dest}")
    dest.mkdir(parents=True)
    for name in ("inference_wrapper.py", "compliance_adapter.py"):
        shutil.copy2(ROOT / "src/inference" / name, dest / name)
    shutil.copytree(video_dir, dest / "raw_video_results")
    shutil.copytree(rerun / "dataset_comparison", dest / "dataset_comparison")
    shutil.copy2(ROOT / f"experiments/week6/{RUN}/selection.json", dest / "selection.json")

    # Relative paths make the included summary usable outside ce_project.
    for item in results:
        item["per_frame_output"] = str(Path("raw_video_results") / item["model"] /
                                        (Path(item["video"]).stem + "_frames.jsonl"))
    (dest / "video_summary.json").write_text(json.dumps(video_summary, indent=2) + "\n")
    (dest / "raw_video_results/video_summary.json").write_text(json.dumps(video_summary, indent=2) + "\n")

    line_counts = {}
    for model, (pt, onnx) in model_paths().items():
        metadata = json.loads(onnx.with_suffix(".export_info.json").read_text())
        for extension, source in (("pt", pt), ("onnx", onnx)):
            if hashlib.sha256(source.read_bytes()).hexdigest() != metadata[f"{extension}_sha256"]:
                raise ValueError(f"Checkpoint changed since export: {source}")
            shutil.copy2(source, dest / f"{model}_best.{extension}")
        shutil.copy2(onnx.with_suffix(".export_info.json"), dest / f"{model}_best.export_info.json")
        count = 0
        with (dest / f"{model}_compliance_detections.jsonl").open("w") as out:
            for source in sorted((video_dir / f"{model}_onnx").glob("*_frames.jsonl")):
                lines = source.read_text().splitlines()
                item = next(r for r in results if r["model"] == f"{model}_onnx"
                            and Path(r["video"]).stem == source.stem.removesuffix("_frames"))
                if len(lines) != item["sampled_frames"]:
                    raise ValueError(f"Incomplete frame outputs: {source}")
                for line in lines:
                    frame = normalize_prediction(json.loads(line))
                    frame["model"] = model
                    frame["class_mapping"] = "ppe-compliance-5class-v1"
                    out.write(json.dumps(frame, allow_nan=False) + "\n")
                    count += 1
        line_counts[model] = count

    (dest / "requirements.txt").write_text("\n".join(
        f"{p}=={importlib.metadata.version(p)}"
        for p in ("ultralytics", "torch", "onnx", "onnxruntime", "opencv-python", "numpy")
    ) + "\n")
    (dest / "README.md").write_text('''# Five-class PPE integration handoff

These are the uploaded trained checkpoints, exported and tested locally.
Training was not repeated: the original curated five-class dataset is missing.
The imported accuracy reports are separate from these local rerun results.

## Use

```python
from inference_wrapper import UnifiedInferenceWrapper
from compliance_adapter import normalize_prediction

detector = UnifiedInferenceWrapper("yolo11n_best.onnx", conf=0.25, device="cpu")
# frame: OpenCV BGR uint8 image
prediction = normalize_prediction(detector.predict(frame))
```

`yolo11n_compliance_detections.jsonl` and
`yolo26n_compliance_detections.jsonl` contain all sampled frames from the four
videos, using ONNX CPU inference. Each line includes video, frame index,
video-relative timestamp, image dimensions and detections. Empty detection
arrays are retained. Boxes are `[x1, y1, x2, y2]` in original-image pixels.
Confidence and boxes are unchanged by the adapter.

## Class mapping

| Checkpoint class_id | Raw name | Compliance name |
|---|---|---|
| 0 | helmet | helmet |
| 1 | no_helmet | no_helmet |
| 2 | person | person |
| 3 | vest | safety_vest |
| 4 | no_vest | no_safety_vest |

`source_class_name` retains the detector name. Class IDs belong to this
checkpoint and differ from the old 11-class models. Integrate using class names.
The adapter does not associate objects with people, infer violations from
missing detections, or generate compliance events.

## Validation and configuration

- Input: 640, confidence: 0.25, NMS IoU: 0.7, CPU.
- Both models tested against their own ONNX exports on 141 local images.
- One-to-one same-class matching at IoU >= 0.99; see dataset_comparison/.
- Four videos x two models x two backends: 16 runs, up to 150 frames each.
- All raw PT/ONNX frame outputs are in raw_video_results/.
- Video timings include the first prediction and are not warmed-up benchmarks.
- selection.json records the friend's selected YOLO11n threshold; this local
  rerun uses 0.25 for both models to match the existing comparison setup.
- Local dependency versions are recorded in requirements.txt.

The existing 11-class test labels cannot measure these five-class models'
accuracy directly. Backend agreement does not establish detection accuracy.
''')
    manifest = {
        "source_commit": "9ced55c00df121f2ce58257d6219353482b297b2",
        "training_repeated": False, "video_runs": len(results),
        "onnx_jsonl_frames": line_counts,
        "files": {str(p.relative_to(dest)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(dest.rglob("*")) if p.is_file()},
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    archive = shutil.make_archive(str(dest), "zip", root_dir=dest.parent, base_dir=dest.name)
    print(json.dumps({"handoff": str(dest), "archive": archive,
                      "video_runs": len(results), "onnx_jsonl_frames": line_counts}, indent=2))


if __name__ == "__main__":
    main()
