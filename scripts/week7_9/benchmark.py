"""Controlled Mac ONNX CPU benchmark. Run from ce_project; see README in results.

No training or checkpoint modification. Each case/block runs in a fresh process.
Disk decode, session creation, warm-up and log writing are outside measured time.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CASES = {'yolo11n_fp32': ('yolo11n', 0), 'yolo26n_fp32': ('yolo26n', 0),
         'yolo11n_threads4': ('yolo11n', 4)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2) + '\n')


def worker(args):
    import ast
    import threading
    import cv2
    import numpy as np
    import onnxruntime as ort
    import psutil
    cv2.setNumThreads(1)
    ort.disable_telemetry_events()
    name, threads = CASES[args.case]
    model = ROOT / f'models/{name}/{name}_best.onnx'
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(str(model), options, providers=['CPUExecutionProvider'])
    assert session.get_providers() == ['CPUExecutionProvider']
    inp = session.get_inputs()[0]
    assert inp.shape == [1, 3, 640, 640] and inp.type == 'tensor(float)'
    names = ast.literal_eval(session.get_modelmeta().custom_metadata_map['names'])
    assert names == {0:'helmet', 1:'no_helmet', 2:'person', 3:'vest', 4:'no_vest'}
    manifest = json.loads((args.out / 'inputs.json').read_text())
    images = []
    for item in manifest:
        path = ROOT / item['path']
        assert sha(path) == item['sha256'], path
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f'Cannot decode {path}')
        images.append(image)

    def preprocess(image):
        h, w = image.shape[:2]
        ratio = min(640 / h, 640 / w)
        nw, nh = round(w * ratio), round(h * ratio)
        resized = cv2.resize(image, (nw, nh), interpolation=cv2.INTER_LINEAR)
        dw, dh = (640 - nw) / 2, (640 - nh) / 2
        padded = cv2.copyMakeBorder(resized, round(dh-.1), round(dh+.1),
                                   round(dw-.1), round(dw+.1), cv2.BORDER_CONSTANT,
                                   value=(114,114,114))
        tensor = np.ascontiguousarray(padded[:,:,::-1].transpose(2,0,1)[None], dtype=np.float32)
        return tensor / np.float32(255)

    def postprocess(raw):
        # YOLO26 end-to-end export: decoded xyxy/conf/class, already selected.
        if raw.shape[-1] == 6:
            det = raw[0]
            return det[det[:,4] > args.conf][:300].copy()
        # YOLO11: xywh + 5 class probabilities, no objectness channel.
        pred = raw[0].T
        cls = pred[:,4:].argmax(1)
        score = pred[:,4:].max(1)
        keep = score > args.conf
        box, score, cls = pred[keep,:4].copy(), score[keep], cls[keep]
        box[:,:2] -= box[:,2:] / 2
        box[:,2:] += box[:,:2]
        order = np.argsort(-score, kind='stable')[:30000]
        chosen = []
        while len(order) and len(chosen) < 300:
            i = order[0]
            chosen.append(i)
            rest = order[1:]
            lo = np.maximum(box[i,:2], box[rest,:2])
            hi = np.minimum(box[i,2:], box[rest,2:])
            intersection = np.maximum(hi-lo, 0).prod(1)
            area = np.maximum(box[:,2:]-box[:,:2], 0).prod(1)
            iou = intersection / (area[i]+area[rest]-intersection+1e-7)
            order = rest[(cls[rest] != cls[i]) | (iou <= args.iou)]
        return np.column_stack((box[chosen], score[chosen], cls[chosen])).astype(np.float32)

    def predict(image):
        t0 = time.perf_counter_ns()
        tensor = preprocess(image)
        t1 = time.perf_counter_ns()
        raw = session.run(None, {inp.name:tensor})[0]
        t2 = time.perf_counter_ns()
        detections = postprocess(raw)
        t3 = time.perf_counter_ns()
        return detections, [(t1-t0)/1e6, (t2-t1)/1e6, (t3-t2)/1e6, (t3-t0)/1e6]

    for i in range(args.warmup):
        predict(images[i % len(images)])
    process = psutil.Process()
    stop = threading.Event()
    samples = []
    start = time.perf_counter()
    def monitor():
        while not stop.is_set():
            samples.append({'elapsed_s':time.perf_counter()-start,
                            'rss_bytes':process.memory_info().rss})
            stop.wait(.05)
    monitor_thread = threading.Thread(target=monitor)
    monitor_thread.start()
    cpu0 = process.cpu_times()
    start = time.perf_counter()
    rows, predictions = [], []
    try:
        for item, image in zip(manifest, images):
            det, timing = predict(image)
            rows.append(dict(image=item['path'], preprocess_ms=timing[0], inference_ms=timing[1],
                             postprocess_ms=timing[2], latency_ms=timing[3], detections=len(det)))
            predictions.append({'image':item['path'], 'detections_640_xyxy_conf_class':det.tolist()})
        wall = time.perf_counter()-start
        cpu1 = process.cpu_times()
    finally:
        stop.set()
        monitor_thread.join()
    samples.append({'elapsed_s':wall, 'rss_bytes':process.memory_info().rss})
    cpu_s = cpu1.user+cpu1.system-cpu0.user-cpu0.system
    summary = dict(case=args.case, block=args.block, model=str(model.relative_to(ROOT)),
                   model_sha256=sha(model), pt_sha256=sha(model.with_suffix('.pt')),
                   model_bytes=model.stat().st_size, input_sha256=sha(args.out/'inputs.json'),
                   calls=len(rows), warmups=args.warmup, confidence=args.conf, nms_iou=args.iou,
                   max_det=300, intra_op_threads=threads, inter_op_threads=1,
                   execution_mode='ORT_SEQUENTIAL', graph_optimization='ORT_ENABLE_ALL',
                   provider=session.get_providers(), input_shape=inp.shape, input_type=inp.type,
                   outputs=[{'shape':x.shape,'type':x.type} for x in session.get_outputs()],
                   class_names=names, wall_s=wall, process_cpu_s=cpu_s,
                   cpu_percent=100*cpu_s/wall, cpu_percent_one_core_is_100=True,
                   mean_rss_mib=float(np.mean([s['rss_bytes'] for s in samples]))/2**20,
                   peak_rss_mib=max(s['rss_bytes'] for s in samples)/2**20,
                   mean_ms=float(np.mean([r['latency_ms'] for r in rows])),
                   p95_ms=float(np.percentile([r['latency_ms'] for r in rows],95)),
                   pipeline_fps=1000/float(np.mean([r['latency_ms'] for r in rows])),
                   loop_fps=len(rows)/wall,
                   environment={'python':sys.version, 'platform':platform.platform(),
                                'machine':platform.machine(),'logical_cpus':os.cpu_count(),
                                'processor':platform.processor(), 'onnxruntime':ort.__version__,
                                'numpy':np.__version__, 'opencv':cv2.__version__, 'psutil':psutil.__version__,
                                'env_threads':{k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS']}},
                   measured_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
    stem = args.out / f'{args.case}_block{args.block}'
    write_json(str(stem)+'.json', summary)
    for suffix, records in [('_timings.jsonl',rows),('_resources.jsonl',samples),('_predictions.jsonl',predictions)]:
        Path(str(stem)+suffix).write_text(''.join(json.dumps(r)+'\n' for r in records))
    print(json.dumps(summary), flush=True)


def suite(args):
    args.out.mkdir(parents=True, exist_ok=False)
    paths = sorted((ROOT/'datasets/construction-ppe/images/test').glob('*'))
    paths = [p for p in paths if p.suffix.lower() in {'.jpg','.jpeg','.png'}]
    assert len(paths) == 141, len(paths)
    write_json(args.out/'inputs.json', [{'path':str(p.relative_to(ROOT)), 'sha256':sha(p)} for p in paths])
    write_json(args.out/'protocol.json', dict(command=sys.argv, script_sha256=sha(__file__),
               cases=CASES, blocks=args.blocks, warmup=args.warmup, confidence=args.conf,
               nms_iou=args.iou, timing='decoded BGR image -> letterbox/RGB/FP32 -> ORT -> detections at 640 coordinates',
               excluded='file IO/decode, session load, warm-up, logging, coordinate rescale, rendering, video/event/network work',
               rss='whole fresh worker including decoded 141-image corpus; sampled every 50 ms',
               order='rotating Latin square; one traversal per fresh worker/block'))
    keys = list(CASES)
    for block in range(args.blocks):
        for case in keys[block%3:] + keys[:block%3]:
            command = [sys.executable, str(Path(__file__).resolve()), '--out',str(args.out),
                       '--case',case,'--block',str(block),'--warmup',str(args.warmup),
                       '--conf',str(args.conf),'--iou',str(args.iou)]
            print(f'Running {case}, block {block}', flush=True)
            with (args.out/f'{case}_block{block}_stdout.log').open('w') as log:
                subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f'Completed {args.out}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--case', choices=CASES)
    parser.add_argument('--block',type=int,default=0)
    parser.add_argument('--blocks',type=int,default=3)
    parser.add_argument('--warmup',type=int,default=20)
    parser.add_argument('--conf',type=float,default=0.17617617617617617)
    parser.add_argument('--iou',type=float,default=.7)
    arguments = parser.parse_args()
    if arguments.blocks < 1 or arguments.warmup < 1 or not 0 <= arguments.conf <= 1 or not 0 <= arguments.iou <= 1:
        parser.error('Invalid run counts or thresholds')
    arguments.out = arguments.out.resolve()
    worker(arguments) if arguments.case else suite(arguments)
