"""Checkpoint sets shared by the local Week 6 rerun tools."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = "week6_5class_full_20261105"
MODEL_SETS = ("week6-5class", "legacy")
MODEL_NAMES = ("yolo11n", "yolo26n")


def model_paths(model_set="week6-5class"):
    if model_set not in MODEL_SETS:
        raise ValueError(f"Unknown model set: {model_set}")
    return {
        name: tuple(
            ROOT / "models" / name / (
                f"{name}_best.{extension}" if model_set == "week6-5class"
                else f"legacy_11class/{name}_best.{extension}"
            ) for extension in ("pt", "onnx")
        ) for name in MODEL_NAMES
    }


def output_root(model_set):
    return ROOT / "experiments/week6" / (
        f"{RUN}_local_rerun" if model_set == "week6-5class" else "legacy_local_rerun"
    )
