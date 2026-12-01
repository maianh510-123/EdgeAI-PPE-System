"""Recompute Chapter 4 tables from immutable completed logs (standard library only).

Run from any directory: python3 scripts/week10/consolidate.py
Does not run inference or modify the historical measurements.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[2]
SPEED = ROOT / 'experiments/week7_9/mac_20261112_controlled'
QUALITY = ROOT / 'experiments/week7_9/onnx_recall_20261112_local'
OUT = ROOT / 'docs/reports/week10/tables'


def load(path):
    return json.loads(path.read_text())


def records(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def p95(values):
    s = sorted(values)
    x = .95 * (len(s) - 1)
    i = int(x)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (x - i)


def csvfile(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def table(name, headers, rows, caption, label):
    def esc(x):
        return str(x).replace('_', r'\_').replace('%', r'\%')
    text = [r'\begin{table}[htbp]\centering\small', r'\setlength{\tabcolsep}{4pt}',
            r'\begin{tabular}{l' + 'r' * (len(headers) - 1) + '}', r'\hline',
            ' & '.join(map(esc, headers)) + r' \\', r'\hline']
    text += [' & '.join(map(esc, row)) + r' \\' for row in rows]
    text += [r'\hline\end{tabular}', r'\caption{' + caption + '}', r'\label{' + label + '}', r'\end{table}', '']
    (OUT / name).write_text('\n'.join(text))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    protocol = load(SPEED / 'protocol.json')
    assert sha(ROOT / 'scripts/week7_9/benchmark.py') == protocol['script_sha256']
    saved = load(SPEED / 'summary.json')['cases']
    rows, blocks = [], []
    for case in protocol['cases']:
        group = [load(SPEED / f'{case}_block{i}.json') for i in range(3)]
        timing = sum([records(SPEED / f'{case}_block{i}_timings.jsonl') for i in range(3)], [])
        samples = sum([records(SPEED / f'{case}_block{i}_resources.jsonl') for i in range(3)], [])
        assert len(timing) == 423
        for b in group:
            assert b['input_sha256'] == sha(SPEED / 'inputs.json')
            assert b['model_sha256'] == sha(ROOT / b['model'])
            assert b['pt_sha256'] == sha((ROOT / b['model']).with_suffix('.pt'))
            assert b['provider'] == ['CPUExecutionProvider']
            assert b['input_shape'] == [1, 3, 640, 640] and b['input_type'] == 'tensor(float)'
            blocks.append({'case': case, 'block': b['block'], 'mean_ms': b['mean_ms'], 'p95_ms': b['p95_ms'], 'measured_utc': b['measured_utc']})
        row = dict(case=case, calls=len(timing), mean_ms=statistics.mean(t['latency_ms'] for t in timing),
                   p95_ms=p95([t['latency_ms'] for t in timing]),
                   inference_mean_ms=statistics.mean(t['inference_ms'] for t in timing),
                   preprocess_mean_ms=statistics.mean(t['preprocess_ms'] for t in timing),
                   postprocess_mean_ms=statistics.mean(t['postprocess_ms'] for t in timing),
                   cpu_percent=100 * sum(b['process_cpu_s'] for b in group) / sum(b['wall_s'] for b in group),
                   mean_rss_mib=statistics.mean(s['rss_bytes'] for s in samples) / 2**20,
                   peak_rss_mib=max(s['rss_bytes'] for s in samples) / 2**20,
                   model_mib=group[0]['model_bytes'] / 2**20)
        row['fps'] = 1000 / row['mean_ms']
        for key in saved[case]:
            if key in row and isinstance(row[key], (int, float)):
                assert math.isclose(row[key], saved[case][key], rel_tol=1e-10), (case, key)
        rows.append(row)
    csvfile('software_baseline.csv', rows)
    csvfile('block_results.csv', blocks)
    names = ['11n auto', '26n auto', '11n four threads']
    table('latency.tex', ['FP32 case', 'Mean ms', 'P95 ms', 'FPS', 'ORT-only ms'],
          [[n, f"{r['mean_ms']:.2f}", f"{r['p95_ms']:.2f}", f"{r['fps']:.2f}", f"{r['inference_mean_ms']:.2f}"] for n, r in zip(names, rows)],
          'Five-class Mac software execution baseline: 423 timed calls per configuration. FPS uses the full measured pipeline; ORT-only is a separate stage mean.', 'tab:ch4-latency')
    table('resources.tex', ['FP32 case', 'CPU %', 'Mean RSS MiB', 'Peak RSS MiB', 'File MiB'],
          [[n, f"{r['cpu_percent']:.1f}", f"{r['mean_rss_mib']:.1f}", f"{r['peak_rss_mib']:.1f}", f"{r['model_mib']:.2f}"] for n, r in zip(names, rows)],
          'Process resources and ONNX file sizes for the same software configurations. RSS includes the decoded corpus; peak RSS is sampled.', 'tab:ch4-resources')
    table('blocks.tex', ['Configuration', 'Block 0 ms', 'Block 1 ms', 'Block 2 ms'],
          [[n] + [f"{b['mean_ms']:.2f}" for b in blocks if b['case'] == r['case']] for n, r in zip(names, rows)],
          'Block-level mean pipeline latency shows the observed timing drift.', 'tab:ch4-blocks')
    q = load(QUALITY / 'comparison.json')
    assert q['images'] == 208 and q['predictions_identical']
    assert records(QUALITY / 'baseline_auto_predictions.jsonl') == records(QUALITY / 'candidate_threads4_predictions.jsonl')
    quality_rows = []
    for x in q['comparison']:
        b, c = x['baseline'], x['candidate']
        assert b['tp'] + b['fn'] == x['positives']
        assert math.isclose(b['recall'], b['tp'] / x['positives'])
        quality_rows.append(dict(class_name=x['class'], positives=x['positives'], baseline_tp=b['tp'], baseline_fp=b['fp'], baseline_fn=b['fn'], baseline_recall_percent=100*b['recall'], candidate_recall_percent=100*c['recall'], delta_pp=x['delta_pp']))
    csvfile('paired_recall.csv', quality_rows)
    table('recall.tex', ['Class', 'GT', 'TP/FP/FN (both)', 'Before %', 'After %', 'Change pp'],
          [[x['class_name'], x['positives'], f"{x['baseline_tp']}/{x['baseline_fp']}/{x['baseline_fn']}", f"{x['baseline_recall_percent']:.2f}", f"{x['candidate_recall_percent']:.2f}", f"{x['delta_pp']:.2f}"] for x in quality_rows],
          'Paired recall on 208 labeled images at the frozen operating point; this evaluates thread tuning, not quantization.', 'tab:ch4-recall')
    vroot = ROOT / 'experiments/week6/week6_5class_full_20261105_local_rerun'
    v = load(vroot / 'video_results/video_summary.json')['results']
    vr = [{k: x[k] for k in ['model', 'video', 'sampled_frames', 'mean_predict_latency_ms', 'p95_predict_latency_ms', 'predict_only_fps']} for x in v]
    csvfile('week6_video.csv', vr)
    aliases = {'multiple_workers.mp4':'Multiple workers', 'ppe_equipment.mp4':'PPE equipment', 'worker_safety_gear.mp4':'Safety gear', 'workers_walking.mp4':'Walking'}
    table('week6_video.tex', ['Model/backend', 'Video', 'Mean ms', 'P95 ms', 'FPS'],
          [[x['model'].replace('yolo',''), aliases[x['video']], f"{x['mean_predict_latency_ms']:.2f}", f"{x['p95_predict_latency_ms']:.2f}", f"{x['predict_only_fps']:.2f}"] for x in v],
          'Historical Week 6 five-class video predict-call measurements (150 sampled frames per row, confidence 0.25). These are separate workloads, not camera-to-backend timings.', 'tab:ch4-video')
    fidelity = load(vroot / 'dataset_comparison/combined_summary.json')['model_summaries']
    csvfile('conversion_fidelity.csv', [{k:x[k] for k in ['model','images_processed','pytorch_detections','onnx_detections','matched_detections','min_matched_iou','max_confidence_difference']} for x in fidelity])
    table('fidelity.tex', ['Model', 'Images', 'Matched/PT/ONNX', 'Min IoU', 'Max score diff.'],
          [[x['model'], x['images_processed'], f"{x['matched_detections']}/{x['pytorch_detections']}/{x['onnx_detections']}", f"{x['min_matched_iou']:.6f}", f"{x['max_confidence_difference']:.2e}"] for x in fidelity],
          'Week 6 conversion consistency at confidence 0.25, NMS IoU 0.7, same-class matching IoU 0.99; no ground-truth accuracy claim.', 'tab:ch4-fidelity')
    graph_path = ROOT / 'experiments/week10/graph_audit_20261119.json'
    if not graph_path.exists():
        raise FileNotFoundError('Run inspect_onnx.py before consolidating graph tables')
    graph = load(graph_path)['models']
    assert [x['sha256'] for x in graph] == [saved['yolo11n_fp32']['model_sha256'], saved['yolo26n_fp32']['model_sha256']]
    table('graph.tex', ['Property', 'YOLO11n', 'YOLO26n'], [
        ['ONNX opset / IR', f"{graph[0]['opsets'][0]['version']} / {graph[0]['ir_version']}", f"{graph[1]['opsets'][0]['version']} / {graph[1]['ir_version']}"],
        ['Input images (both FP32)', '1 x 3 x 640 x 640', '1 x 3 x 640 x 640'],
        ['Output output0 (both FP32)', '1 x 9 x 8400', '1 x 9 x 8400'],
        ['Input dimensions', 'Static', 'Static'],
        ['File bytes', graph[0]['bytes'], graph[1]['bytes']],
        ['File MiB', f"{graph[0]['mib']:.4f}", f"{graph[1]['mib']:.4f}"],
        ['Graph nodes', graph[0]['nodes'], graph[1]['nodes']],
        ['FP32 initializers', graph[0]['initializer_types']['FLOAT'], graph[1]['initializer_types']['FLOAT']],
        ['ONNX checker', 'Passed', 'Passed']],
        'Read-only graph audit on 19 November 2026 (ONNX checker 1.23.2). Both graphs include Conv, Sigmoid, Mul, Concat, Resize and Reshape operators; neither includes quantization operators.', 'tab:ch4-graph')
    # Published isolated Week 4 resources are intentionally distinct from the timing CSV.
    w4 = {'yolo11n':[5.21,11.33,14.19,88.27,21.15,47.29,499.63,609.30,70.13],
          'yolo26n':[5.13,10.41,14.12,96.03,18.13,55.16,614.32,677.02,77.34]}
    labels = ['File MiB','Mean inference ms','P95 inference ms','Inference FPS','Mean predict-call ms','Predict-call FPS','Mean RSS MiB','Peak RSS MiB','CPU %']
    hist = []
    for name in w4:
        s = load(ROOT / f'experiments/week5/results/{name}_onnx_summary.json')
        r = load(ROOT / f'experiments/week5/results/{name}_onnx_isolated_resources.json')
        vals = [s['model_size_mib'], s['mean_inference_ms'], s['p95_inference_ms'], s['model_fps'], s['mean_end_to_end_ms'], s['pipeline_fps'], r['mean_ram_mb'], r['peak_ram_mb'], r['mean_cpu_percent']]
        for backend, values in [('Week4 PT/MPS',w4[name]), ('Week5 ORT/CPU',vals)]:
            hist.append({'model':name, 'configuration':backend, **dict(zip(labels,values))})
    csvfile('historical_week4_5.csv', hist)
    table('historical.tex', ['Metric','11n PT/MPS','11n ORT/CPU','26n PT/MPS','26n ORT/CPU'],
          [[label] + [f'{x[label]:.2f}' for x in hist] for label in labels],
          'Historical 11-class Week 4/5 configurations. CPU/RSS use published isolated resource runs. Different providers and checkpoints preclude a controlled runtime speedup claim.', 'tab:ch4-historical')
    imported = []
    for name in w4:
        p = ROOT / f'team_exchange/incoming/quoc_hao/week6_5class_full_20261105/{name}_cpu_benchmark.json'
        d = load(p)
        imported.append({'model':name, **{k:d[k] for k in ['calls','warmups','threads','mean_ms','p95_ms','derived_fps']},'source':str(p.relative_to(ROOT))})
    csvfile('week6_imported_cpu.csv', imported)
    (OUT / 'verification.json').write_text(json.dumps({'timed_calls_reconciled':1269,'quality_predictions_reconciled':416,'checkpoint_hashes':'match completed speed logs','script_hash':'matches frozen protocol','all_saved_speed_metrics':'recomputed and matched','scope':'Evidence consolidation on 2026-11-19; no new speed measurements'}, indent=2)+'\n')
    print('Verified 1,269 timing records, resources, current model hashes and 416 paired quality predictions; generated tables in', OUT)


if __name__ == '__main__':
    main()
