# Paired ONNX recall — 208-image evaluation split

[Raw protocol, file hashes, predictions and counts](../../../experiments/week7_9/onnx_recall_20261112_local/). No new speed benchmark was run.

| Class | Positives | Baseline TP / FN | Candidate TP / FN | Baseline recall | Candidate recall | Change (pp) |
|---|---:|---:|---:|---:|---:|---:|
| no_helmet | 49 | 10 / 39 | 10 / 39 | 20.41% | 20.41% | +0.00 |
| no_vest | 58 | 42 / 16 | 42 / 16 | 72.41% | 72.41% | +0.00 |

Confidence 0.17617617617617617, NMS IoU 0.7, matching IoU 0.5; same five-class FP32 ONNX checkpoint, CPUExecutionProvider, batch 1, square 640, identical preprocessing/evaluator. Baseline automatic intra-op threads; candidate four threads. Both run sequentially in fresh processes. Prediction logs identical: **True**.

Acceptance remains **pending**: the sender's per-class zero-recall-drop limits are proposed, not team-approved. These are research-label regression results, not an independent annotation audit or deployment-safety validation. The existing speed experiment found a 2.93% lower pooled mean latency but larger between-block drift, so no reliable speed benefit is established.
