# Working models

Active five-class models:

- `yolo11n/yolo11n_best.pt` and `yolo11n/yolo11n_best.onnx`.
- `yolo26n/yolo26n_best.pt` and `yolo26n/yolo26n_best.onnx`.

Read `active_model_set.json` and the export sidecars for names, paths and hashes.
Both models use `helmet`, `no_helmet`, `person`, `vest`, `no_vest`.
`legacy_11class/` folders contain old checkpoints; dated subfolders retain provenance.
The `weights/` and `exports/` folders are legacy placeholders, not the active model set.

Working binaries are ignored by Git. README, manifests and export metadata are
eligible for Git. Preserve the source package, record links/checksums, and place
selected deliverable models in an outgoing package only after explicit review.
Existing approved Mai Anh package files have exact `.gitignore` exceptions.
Never infer IDs from a generic class-list order; use checkpoint metadata.
