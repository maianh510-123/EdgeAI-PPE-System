# November 27 YOLO11n video test

Use `best.pt` to run PPE detection on a video and save an annotated MP4. The model predicts five classes: `helmet`, `no_helmet`, `person`, `vest`, and `no_vest`.

## 1. Set up Python

On macOS, open Terminal at the `ce_project` repository root. With Python 3.12 installed, run these commands in the same Terminal tab.

```bash
cd train_27_11_2026
train_dir="$PWD"
ppe_venv="$HOME/.venvs/ppe-nov27"
python3.12 -m venv "$ppe_venv"
"$ppe_venv/bin/python" -m pip install "ultralytics==8.4.170"
```

The virtual environment can be reused. In a new Terminal tab, return to the training folder and set `train_dir` and `ppe_venv` again.

## 2. Run a video test

Put `multiple_workers.mp4` in `DATA/` if it is missing locally. The original files are in the [project's Google Drive DATA folder](https://drive.google.com/drive/folders/1IuqfNnoxR0mejBr5ikQl2E53Q94yZZN0).

```bash
"$ppe_venv/bin/yolo" predict \
  model="$train_dir/best.pt" \
  source="$train_dir/DATA/multiple_workers.mp4" \
  imgsz=960 conf=0.25 iou=0.7 device=cpu rect=False \
  vid_stride=10 save=True project="$train_dir/results/manual" name=nov27
```

- To test another clip, change the filename on the `source=` line.
- `vid_stride=10` processes every tenth frame for a quick visual check. Set `vid_stride=1` to process every frame.
- `conf=0.25` is the minimum displayed detection confidence.

## 3. Test all videos

After setup, run this command to test every MP4 directly inside `DATA/` in one run.

```bash
"$ppe_venv/bin/yolo" predict \
  model="$train_dir/best.pt" \
  source="$train_dir/DATA/*.mp4" \
  imgsz=960 conf=0.25 iou=0.7 device=cpu rect=False \
  vid_stride=10 save=True project="$train_dir/results/manual" name=nov27-all
```

The current download has eight source clips. The run saves one annotated MP4 per clip in `results/manual/nov27-all/`.

## 4. View the result

```bash
open "$train_dir/results/manual"
```

Open the annotated MP4s in the run folder reported by YOLO. Repeated runs get a numbered suffix, such as `nov27-2/` or `nov27-all-2/`.

The local batch under `results/2026-11-27_150702_nov27_drive_videos/` covers the eight original Drive clips at three sampled frames per second. Its `summary.json` records the settings and prediction counts. These clips have no ground-truth labels, so use them to inspect predictions visually. GitHub contains the test instructions and the [labeled evaluation summary](../experiments/model_evaluation/2026-11-27_145714_nov27_yolo11n_cpu/checkpoint_comparison.json). Download the inputs from Drive and run the commands above to generate local previews.

## Files in this folder

| File or folder | Purpose |
| --- | --- |
| `best.pt` | Selected inference checkpoint from epoch 11 |
| `resume_latest.pt` | Final training checkpoint from epoch 50 |
| `args.yaml`, `results.csv`, `run_info.json` | Training settings, logged metrics, and metadata |
| `DATA/` | Local input videos |
| `results/` | Local annotated videos and test summaries |
