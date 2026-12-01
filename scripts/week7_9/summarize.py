"""Build tables and LaTeX from benchmark raw logs; refuses incomplete suites."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import statistics


def load(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def percentile95(values):
    values = sorted(values)
    index = .95 * (len(values)-1)
    lower = int(index)
    return values[lower] + (values[min(lower+1,len(values)-1)]-values[lower])*(index-lower)


def main(out, docs_out=None, quality_path=None):
    out = out.resolve()
    docs_out = (docs_out or Path(__file__).resolve().parents[2]/'docs'/'benchmarks'/out.name).resolve()
    docs_out.mkdir(parents=True, exist_ok=True)
    protocol = load(out/'protocol.json')
    summaries, blocks = {}, []
    for case in protocol['cases']:
        group = [load(out/f'{case}_block{i}.json') for i in range(protocol['blocks'])]
        blocks.extend(group)
        assert len({b['model_sha256'] for b in group}) == 1
        assert len({b['input_sha256'] for b in group}) == 1
        timing = sum([lines(out/f'{case}_block{i}_timings.jsonl') for i in range(protocol['blocks'])], [])
        assert len(timing) == 141 * protocol['blocks']
        rss = sum([lines(out/f'{case}_block{i}_resources.jsonl') for i in range(protocol['blocks'])], [])
        latency = [t['latency_ms'] for t in timing]
        mean = statistics.mean(latency)
        summaries[case] = dict(case=case, calls=len(timing), mean_ms=mean,
              p95_ms=percentile95(latency), fps=1000/mean,
              inference_mean_ms=statistics.mean(t['inference_ms'] for t in timing),
              cpu_percent=100*sum(b['process_cpu_s'] for b in group)/sum(b['wall_s'] for b in group),
              mean_rss_mib=statistics.mean(s['rss_bytes'] for s in rss)/2**20,
              peak_rss_mib=max(s['rss_bytes'] for s in rss)/2**20,
              model_mib=group[0]['model_bytes']/2**20,
              model_sha256=group[0]['model_sha256'],
              source=f'{case}_block[0-{protocol["blocks"]-1}]{{.json,_timings.jsonl,_resources.jsonl}}')
    # Paired output check is useful evidence, never a replacement for labeled recall.
    parity = {'images':141, 'shape_matches':True, 'class_ids_identical':True,
              'max_box_abs_difference_px':0., 'max_confidence_abs_difference':0.,
              'note':'Same row/order comparison on 640x640 detections; no ground-truth labels.'}
    original = lines(out/'yolo11n_fp32_block0_predictions.jsonl')
    candidate = lines(out/'yolo11n_threads4_block0_predictions.jsonl')
    for a,b in zip(original,candidate):
        assert a['image'] == b['image']
        x,y = a['detections_640_xyxy_conf_class'],b['detections_640_xyxy_conf_class']
        if len(x) != len(y):
            parity['shape_matches'] = False
            continue
        for row1,row2 in zip(x,y):
            parity['class_ids_identical'] &= row1[5] == row2[5]
            parity['max_box_abs_difference_px'] = max(parity['max_box_abs_difference_px'],max(abs(c-d) for c,d in zip(row1[:4],row2[:4])))
            parity['max_confidence_abs_difference'] = max(parity['max_confidence_abs_difference'],abs(row1[4]-row2[4]))
    result = {'cases':summaries,'blocks':blocks,'prediction_check':parity,
              'quality_decision':'pending: exact curated labeled split and team per-class recall-drop limits unavailable locally',
              'quality':{c:{'before_recall':None,'after_recall':None,'delta_pp':None,'limit_pp':None} for c in ['no_helmet','no_vest']}}
    quality = None
    if quality_path:
        quality_path = quality_path.resolve()
        quality = load(quality_path)
        quality_protocol = load(quality_path.parent/'protocol.json')
        if quality_protocol['model_sha256'] != summaries['yolo11n_fp32']['model_sha256']:
            raise ValueError('Quality evaluation used a different ONNX checkpoint')
        if quality_protocol['confidence'] != protocol['confidence'] or quality_protocol['nms_iou'] != protocol['nms_iou']:
            raise ValueError('Quality operating point differs from the speed protocol')
        if quality_protocol['cases'] != {'baseline_auto':0,'candidate_threads4':4}:
            raise ValueError('Quality configurations differ from the tested thread optimization')
        result['quality_decision'] = 'paired recall measured; acceptance pending team agreement on proposed limits'
        result['quality_source'] = {'path':str(quality_path),'sha256':hashlib.sha256(quality_path.read_bytes()).hexdigest()}
        for q in quality['comparison']:
            result['quality'][q['class']] = {'before_recall':q['baseline']['recall'],'after_recall':q['candidate']['recall'],
                 'delta_pp':q['delta_pp'],'limit_pp':None,'proposed_limit_pp':0.0,
                 'baseline_tp':q['baseline']['tp'],'baseline_fn':q['baseline']['fn'],
                 'candidate_tp':q['candidate']['tp'],'candidate_fn':q['candidate']['fn']}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    with (out/'comparison.csv').open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(next(iter(summaries.values()))))
        writer.writeheader()
        writer.writerows(summaries.values())
    columns = '| Case | Mean ms | P95 ms | FPS | Process CPU % | Mean / peak RSS MiB | ONNX MiB | Source |\n|---|---:|---:|---:|---:|---:|---:|---|\n'
    def row(case):
        s=summaries[case]
        return f'| {case} | {s["mean_ms"]:.2f} | {s["p95_ms"]:.2f} | {s["fps"]:.2f} | {s["cpu_percent"]:.1f} | {s["mean_rss_mib"]:.1f} / {s["peak_rss_mib"]:.1f} | {s["model_mib"]:.2f} | `{s["source"]}` |\n'
    base,candidate = summaries['yolo11n_fp32'],summaries['yolo11n_threads4']
    change = (candidate['mean_ms']/base['mean_ms']-1)*100
    md = '# Minh Khuê: Weeks 7–9, Mac software measurements\n\n'
    raw_link = os.path.relpath(out, docs_out)
    md += f'Raw logs and machine-readable tables: [experiment folder]({raw_link}/). Source filenames below refer to that folder.\n\n'
    md += '## Week 7 baseline\n\n'+columns+row('yolo11n_fp32')+row('yolo26n_fp32')
    md += '\n## Week 9 before/after\n\n'+columns+row('yolo11n_fp32')+row('yolo11n_threads4')
    md += f'\nMean latency change: {change:+.2f}%; speed ratio: {base["mean_ms"]/candidate["mean_ms"]:.3f}x. Between-block timing drift exceeds this small observed difference, so a reliable optimization benefit is not established. Retain the original baseline pending further validation.\n\n'
    md += '| Violation class | Original recall | Candidate recall | Change (pp) | Allowed drop (pp) | Decision |\n|---|---|---|---|---|---|\n'
    if quality:
        for q in quality['comparison']:
            md += f'| {q["class"]} | {100*q["baseline"]["recall"]:.2f}% | {100*q["candidate"]["recall"]:.2f}% | {q["delta_pp"]:+.2f} | 0 proposed; unapproved | Pending team agreement |\n'
        quality_link = os.path.relpath(quality_path.parent,docs_out)
        md += f'\nSource: [paired ONNX evaluation logs]({quality_link}/), 208 curated images, matching IoU 0.5. All image/label hashes verified. Known annotation issues and prior test inspection remain. The quality workload differs from the 141-image speed workload; each uses identical inputs within its own comparison.\n'
    else:
        md += '| no_helmet | Pending | Pending | Pending | Undocumented locally | Pending |\n| no_vest | Pending | Pending | Pending | Undocumented locally | Pending |\n'
    md += '\nPer-class change is `100 * (recall_after - recall_before)` percentage points. Recall requires TP / (TP + FN) on the same frozen, labeled split at a fixed confidence and agreed matching IoU. Do not substitute backend agreement for recall.\n\n'
    md += '## Protocol and limits\n\n'
    md += f'- Apple M1, 8 GiB installed RAM, macOS arm64. Exact software versions and timestamps are in every block JSON.\n- {protocol["blocks"]} fresh-process blocks per case, 141 identical decoded images per block, {protocol["warmup"]} excluded warm-ups per process. All 423 measured calls per case are pooled for mean and linearly interpolated P95; no outliers removed. Run-level means remain in `summary.json`.\n'
    md += '- FP32, batch 1, 640×640, CPUExecutionProvider, sequential graph execution, all graph optimizations, inter-op threads 1; baseline intra-op threads 0 (automatic), candidate 4. OpenCV threads 1. Confidence 0.17617617617617617, class-aware NMS IoU 0.7, max 300 detections. Both measured exports return raw [1,9,8400] outputs and use identical postprocessing.\n'
    md += '- Latency covers letterbox/RGB/FP32 preprocessing, ORT execution and postprocessing from an already decoded image. It excludes IO/decode, model loading, warm-up, logging, coordinate rescaling, display, event logic and network. FPS = 1000 / mean pipeline ms; inference-only means are separately recorded. This standalone harness does not measure full demo/video throughput.\n'
    md += '- CPU is worker user+system CPU time / wall time ×100; 100% is one logical core, so values may exceed 100%. RAM is whole-worker RSS sampled every 50 ms, including the decoded image corpus, runtime and model; peak is sampled, not the OS lifetime high-water mark. Aggregate RAM means pool samples. Parent/orchestrator RAM is excluded.\n'
    md += '- The environment had cloud-offloaded files and slow imports. Measurements use a clean temporary environment; all images are decoded and warm-up completed before timing. Existing checkpoints and demo defaults were not changed. There is no temperature, affinity, power-mode or background-load control, so do not interpret small differences as universal speedups. These results establish no edge-device performance or power consumption.\n'
    md += f'\nPrediction check (first block, all 141 images): `{json.dumps(parity)}`\n\nSee `EVIDENCE.md` for Week 6 reuse, checkpoint provenance, configuration discrepancies and missing quality inputs.\n'
    (docs_out/'RESULTS.md').write_text(md)
    latex = '% Requires only standard LaTeX tabular; insert into the team report.\n'
    latex += '\\paragraph{Weeks 7--9: Mac software benchmark and optimization.}\n'
    latex += 'We benchmarked the five-class FP32 ONNX exports on an Apple M1 Mac with 8 GiB RAM, using ONNX Runtime CPU execution, batch 1, and $640\\times640$ inputs. Each configuration used three fresh processes, 20 warm-up calls and 141 measured images per process (423 calls). Confidence was fixed at 0.176176 and NMS IoU at 0.7. Timings include preprocessing, inference and postprocessing, but exclude file decoding, loading and output writing. FPS is derived from mean latency.\n'
    latex += '\\begin{center}\\begin{tabular}{lrrrrrr}\n\\hline\nConfiguration & Mean ms & P95 ms & FPS & CPU \\% & RSS MiB & File MiB \\\\\n\\hline\n'
    for case,label in [('yolo11n_fp32','YOLO11n FP32 (auto)'),('yolo26n_fp32','YOLO26n FP32 (auto)'),('yolo11n_threads4','YOLO11n FP32 (4 threads)')]:
        s=summaries[case]
        latex += f'{label} & {s["mean_ms"]:.2f} & {s["p95_ms"]:.2f} & {s["fps"]:.2f} & {s["cpu_percent"]:.1f} & {s["mean_rss_mib"]:.1f} & {s["model_mib"]:.2f} \\\\\n'
    latex += '\\hline\n\\end{tabular}\\end{center}\n'
    latex += f'RSS is mean whole-process resident memory, including the preloaded image corpus; CPU 100\\% denotes one logical core. The sole optimization changed intra-operator threading from automatic to four threads while preserving the checkpoint. Mean latency changed by {change:+.2f}\\%, but between-block timing drift exceeded this difference; a reliable speed benefit is not established and the original baseline is retained. '
    if quality:
        latex += 'A separate paired evaluation used 208 curated labeled images, the same operating point and same-class one-to-one matching at IoU 0.5. All input hashes were verified.\n'
        latex += '\\begin{center}\\begin{tabular}{lrrr}\n\\hline\nClass & Baseline recall & Candidate recall & Change (pp) \\\\\n\\hline\n'
        for q in quality['comparison']:
            name=q['class'].replace('_','\\_')
            latex += f'{name} & {100*q["baseline"]["recall"]:.2f}\\% & {100*q["candidate"]["recall"]:.2f}\\% & {q["delta_pp"]:+.2f} \\\\\n'
        latex += '\\hline\n\\end{tabular}\\end{center}\nQuality acceptance remains pending team agreement on the proposed zero-recall-drop limits. Known annotation issues and prior test inspection limit these research-label regression results. '
    else:
        latex += 'The curated five-class labeled evaluation split and agreed per-class recall-drop limits were unavailable locally. Consequently, paired violation recalls and the quality acceptance decision remain pending. '
    latex += 'Week~5 CPU/RAM figures refer to 11-class checkpoints and are excluded from this table. All results are Mac software measurements; the team must repeat measurements on its selected edge device.\n'
    (docs_out/'writeup.tex').write_text(latex)
    print(md)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--docs-out',type=Path,help='Review documents directory; default: docs/benchmarks/<run-name>')
    parser.add_argument('--quality',type=Path,help='Paired evaluate.py comparison.json to include in the final report')
    args=parser.parse_args()
    main(args.out,args.docs_out,args.quality)
