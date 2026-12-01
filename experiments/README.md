# Runs and measured evidence

Group by phase and unique run: `week7_9/YYYY-MM-DD_<task>_<run-id>/`.
Keep existing completed/interrupted directories as recorded in their protocols.
Store timings/counts/metrics as CSV/JSON, and record input/model hashes, environment,
commands, thresholds and completion in protocol/summary/verification files.

Summaries, CSV metrics, protocols and manifests are eligible for Git. Raw JSONL
prediction/frame streams, media, training trees and stdout logs stay local under
`.gitignore`. Keep important raw data available locally or at a recorded archive
source. Put selected small integration samples in `team_exchange/outgoing/`.

Written findings, selected figures and LaTeX go in `docs/benchmarks/` or
`docs/reports/`; original received evidence stays inside its incoming package.
No folder name alone proves that a run completed or a reported metric is valid.
