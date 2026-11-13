#!/usr/bin/env python3
"""Safely reorganize the PPE project. Preview by default; --apply moves files.

Run from project root: python3 reorganize_ppe.py
Apply stage 1:      python3 reorganize_ppe.py --apply
Preview large data:   python3 reorganize_ppe.py --stage data
Apply large data:     python3 reorganize_ppe.py --stage data --apply
"""
from __future__ import annotations
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# All relative paths refer to the folder containing this script.
# Stage 1: scripts, models, reports, references and experiment evidence.
STAGE_ONE = [
    ("code/yolo11n_best.pt", "models/yolo11n/yolo11n_best.pt"),
    ("code/yolo11n_best.onnx", "models/yolo11n/yolo11n_best.onnx"),
    ("code/yolo11n_best.export_info.json", "models/yolo11n/yolo11n_best.export_info.json"),
    ("code/yolo26n_best.pt", "models/yolo26n/yolo26n_best.pt"),
    ("code/yolo26n_best.onnx", "models/yolo26n/yolo26n_best.onnx"),
    ("code/yolo26n_best.export_info.json", "models/yolo26n/yolo26n_best.export_info.json"),
    ("code/test_models.py", "scripts/week5/test_models.py"),
    ("benchmark_onnx_week5.py", "scripts/week5/benchmark_onnx_week5.py"),
    ("export_onnx_week5.py", "scripts/week5/export_onnx_week5.py"),
    ("verify_onnx_week5.py", "scripts/week5/verify_onnx_week5.py"),
    ("resource_test_onnx_week5.py", "scripts/week5/resource_test_onnx_week5.py"),
    ("make_week5_tables.py", "scripts/week5/make_week5_tables.py"),
    ("benchmark_pytorch.py", "scripts/week4/benchmark_pytorch.py"),
    ("resource_test.py", "scripts/week4/resource_test.py"),
    ("verify_models.py", "scripts/week4/verify_models.py"),
    ("benchmark_output.txt", "experiments/week4/benchmark_output.txt"),
    ("pytorch_fp32_benchmark.csv", "experiments/week4/pytorch_fp32_benchmark.csv"),
    ("system_info.txt", "experiments/week4/system_info.txt"),
    ("week5_comparison_generated.tex", "experiments/week5/week5_comparison_generated.tex"),
    ("week5_results", "experiments/week5/results"),
    ("ref", "references"),
    ("report", "reports/previous_reports"),
]

# Stage 2: moving large/older training data may invalidate saved config paths.
STAGE_DATA = [
    ("ppe-research/datasets", "datasets"),
    ("ppe-research/runs", "experiments/training"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Actually move files (default is preview)")
    parser.add_argument("--stage", choices=("core", "data", "all"), default="core")
    args = parser.parse_args()

    pairs = ((STAGE_ONE if args.stage in ("core", "all") else []) +
             (STAGE_DATA if args.stage in ("data", "all") else []))
    planned = []
    skipped = []
    problems = []

    for source, destination in pairs:
        src = ROOT / source
        dst = ROOT / destination
        if not src.exists():
            # If already moved, report that fact; otherwise show missing.
            if dst.exists():
                skipped.append(f"ALREADY MOVED  {source} -> {destination}")
            else:
                skipped.append(f"NOT FOUND      {source}")
            continue
        if dst.exists():
            problems.append(f"DEST EXISTS     {destination} (will NOT overwrite)")
            continue
        if dst == src or src in dst.parents:
            problems.append(f"INVALID PATH    {source} -> {destination}")
            continue
        planned.append((src, dst, source, destination))

    print(f"Project directory: {ROOT}")
    print(f"Mode: {'APPLY' if args.apply else 'PREVIEW ONLY'} | stage: {args.stage}")
    print("\nMoves:")
    for _, _, source, destination in planned:
        print(f"  {source}  ->  {destination}")
    print("\nNot moved:")
    for msg in skipped + problems:
        print(f"  {msg}")

    if problems:
        print("\nSTOP: Destination conflicts found. No files were moved.")
        raise SystemExit(1)
    if not args.apply:
        print(f"\nPreview complete: {len(planned)} moves. Add --apply to execute.")
        return
    count = 0
    for src, dst, source, destination in planned:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        count += 1
        print(f"MOVED {source} -> {destination}")
    for dirname in ("src/inference", "scripts/week6", "experiments/week6", "reports/week6"):
        (ROOT / dirname).mkdir(parents=True, exist_ok=True)
    print(f"\nCompleted {count} moves. Check your scripts for outdated relative paths.")


if __name__ == "__main__":
    main()
