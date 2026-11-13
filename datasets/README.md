# Working datasets

Use `<dataset-name>/data.yaml`, `images/{train,val,test}/` and corresponding
`labels/` where that matches the dataset's actual format. Put working videos in
`test_videos/`. Preserve original received package inputs under `team_exchange/incoming/`.

Image/video/label payloads stay local. README, YAML, licenses and JSON manifests
are eligible for Git. Store source links and receipt/review documents under
`docs/teammates/` so another machine can obtain the same inputs.

`construction-ppe/data.yaml` describes the historical 11-class labels. The active
models have five classes. The newer labeled five-class splits are in Hào's
received package; consult `docs/teammates/HAO_WEEK7_9_20261112.md`. Do not rename
classes in a YAML as a substitute for converting or validating annotations.
