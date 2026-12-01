"""Paired five-class ONNX recall evaluation. Run from any directory; inputs are read-only."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[2]
NAMES = ['helmet', 'no_helmet', 'person', 'vest', 'no_vest']
CASES = {'baseline_auto': 0, 'candidate_threads4': 4}
CONF = 0.17617617617617617


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def load(path):
    return json.loads(path.read_text())


def relative(path):
    return os.path.relpath(path, ROOT)


def package_path(package, name):
    path = (package / name).resolve()
    if not path.is_relative_to(package.resolve()):
        raise ValueError(f'Manifest path escapes package: {name}')
    return path


def parse_labels(data, width, height):
    labels = []
    for line in data.decode().splitlines():
        parts = [float(v) for v in line.split()]
        if len(parts) != 5:
            raise ValueError('Expected class and four YOLO coordinates')
        c, x, y, w, h = parts
        if not (c.is_integer() and 0 <= c < 5 and np.isfinite(parts).all()
                and all(0 <= v <= 1 for v in parts[1:]) and w > 0 and h > 0):
            raise ValueError(f'Invalid label: {line}')
        labels.append({'class_id': int(c), 'bbox': [(x-w/2)*width, (y-h/2)*height,
                                                     (x+w/2)*width, (y+h/2)*height]})
    return labels


def read_pair(package, row, cache_write=None, cache_read=None):
    image_path = package_path(package, row['package_image'])
    label_path = package_path(package, row['package_label'])
    if cache_read:
        image_path = cache_read / ('image_'+row['image_sha256'])
        label_path = cache_read / ('label_'+row['label_sha256'])
    image_data = image_path.read_bytes()
    label_data = label_path.read_bytes()
    if sha_bytes(image_data) != row['image_sha256'] or sha_bytes(label_data) != row['label_sha256']:
        raise ValueError(f'Image/label hash mismatch: {row["filename"]}')
    image = cv2.imdecode(np.frombuffer(image_data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f'Cannot decode {row["filename"]}')
    height, width = image.shape[:2]
    if [width, height] != row['size']:
        raise ValueError(f'Size mismatch: {row["filename"]}')
    labels = parse_labels(label_data, width, height)
    if cache_write:
        (cache_write/('image_'+row['image_sha256'])).write_bytes(image_data)
        (cache_write/('label_'+row['label_sha256'])).write_bytes(label_data)
    return image, labels


def preprocess(image):
    # Same tensor preparation as the recorded speed harness: square letterbox,
    # RGB, contiguous NCHW float32, divide by 255, no automatic rectangular padding.
    h, w = image.shape[:2]
    ratio = min(640 / h, 640 / w)
    nw, nh = round(w * ratio), round(h * ratio)
    resized = cv2.resize(image, (nw, nh), interpolation=cv2.INTER_LINEAR)
    dw, dh = (640-nw)/2, (640-nh)/2
    left, top = round(dw-.1), round(dh-.1)
    padded = cv2.copyMakeBorder(resized, top, round(dh+.1), left, round(dw+.1),
                               cv2.BORDER_CONSTANT, value=(114,114,114))
    tensor = np.ascontiguousarray(padded[:,:,::-1].transpose(2,0,1)[None], dtype=np.float32)
    return tensor / np.float32(255), ratio, (left, top)


def postprocess(raw, conf, nms_iou):
    if raw.shape != (1,9,8400):
        raise ValueError(f'Expected the frozen five-class raw head, got {raw.shape}')
    pred = raw[0].T
    cls = pred[:,4:].argmax(1)
    scores = pred[:,4:].max(1)
    keep = scores > conf
    boxes, scores, cls = pred[keep,:4].copy(), scores[keep], cls[keep]
    boxes[:,:2] -= boxes[:,2:]/2
    boxes[:,2:] += boxes[:,:2]
    order = np.argsort(-scores, kind='stable')[:30000]
    chosen = []
    areas = np.maximum(boxes[:,2:]-boxes[:,:2], 0).prod(1)
    while len(order) and len(chosen) < 300:
        i = order[0]
        chosen.append(i)
        rest = order[1:]
        lo = np.maximum(boxes[i,:2], boxes[rest,:2])
        hi = np.minimum(boxes[i,2:], boxes[rest,2:])
        inter = np.maximum(hi-lo, 0).prod(1)
        iou = inter/(areas[i]+areas[rest]-inter+1e-7)
        order = rest[(cls[rest] != cls[i]) | (iou <= nms_iou)]
    return np.column_stack((boxes[chosen], scores[chosen], cls[chosen])).astype(np.float32)


def original_coordinates(detections, ratio, padding, width, height):
    result = []
    for row in detections:
        box = row[:4].astype(np.float64).copy()
        box[[0,2]] = np.clip((box[[0,2]]-padding[0])/ratio, 0, width)
        box[[1,3]] = np.clip((box[[1,3]]-padding[1])/ratio, 0, height)
        result.append({'class_id':int(row[5]), 'confidence':float(row[4]), 'bbox':box.tolist()})
    return result


def box_iou(a, b):
    inter = max(0, min(a[2],b[2])-max(a[0],b[0])) * max(0, min(a[3],b[3])-max(a[1],b[1]))
    return inter/max(1e-12, (a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter)


def score(labels, predictions, threshold):
    # Same descending (IoU, GT-index, prediction-index) tie break as Hào's scorer.
    pairs = sorted([(box_iou(g['bbox'],p['bbox']), i, j)
                    for i,g in enumerate(labels) for j,p in enumerate(predictions)
                    if g['class_id'] == p['class_id']], reverse=True)
    used_g, used_p, matches = set(), set(), []
    counts = {name:{'tp':0,'fp':0,'fn':0} for name in NAMES}
    for overlap,i,j in pairs:
        if overlap >= threshold and i not in used_g and j not in used_p:
            used_g.add(i)
            used_p.add(j)
            matches.append({'label_index':i,'prediction_index':j,'iou':overlap})
            counts[NAMES[labels[i]['class_id']]]['tp'] += 1
    for i,g in enumerate(labels):
        if i not in used_g:
            counts[NAMES[g['class_id']]]['fn'] += 1
    for j,p in enumerate(predictions):
        if j not in used_p:
            counts[NAMES[p['class_id']]]['fp'] += 1
    return counts, matches


def worker(args):
    cv2.setNumThreads(1)
    ort.disable_telemetry_events()
    options = ort.SessionOptions()
    options.intra_op_num_threads = CASES[args.worker]
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(str(args.model), options, providers=['CPUExecutionProvider'])
    if session.get_providers() != ['CPUExecutionProvider']:
        raise ValueError('Unexpected execution provider')
    inp = session.get_inputs()[0]
    names = ast.literal_eval(session.get_modelmeta().custom_metadata_map['names'])
    if inp.shape != [1,3,640,640] or inp.type != 'tensor(float)' or names != dict(enumerate(NAMES)):
        raise ValueError('Wrong model input or class mapping')
    rows = load(args.out/'evaluation_manifest.json')
    totals = {name:{'tp':0,'fp':0,'fn':0} for name in NAMES}
    output = args.out/f'{args.worker}_predictions.jsonl'
    with output.open('x') as stream:
        for index,row in enumerate(rows):
            image, labels = read_pair(args.package, row, cache_read=args.cache)
            tensor, ratio, padding = preprocess(image)
            raw = session.run(None, {inp.name:tensor})[0]
            detections = postprocess(raw,args.conf,args.nms_iou)
            height,width = image.shape[:2]
            predictions = original_coordinates(detections,ratio,padding,width,height)
            counts,matches = score(labels,predictions,args.match_iou)
            for name in NAMES:
                for key in totals[name]:
                    totals[name][key] += counts[name][key]
            stream.write(json.dumps({'image':row['package_image'], 'image_sha256':row['image_sha256'],
                         'label_sha256':row['label_sha256'], 'size':[width,height],
                         'labels':labels, 'predictions':predictions,'counts':counts,'matches':matches},allow_nan=False)+'\n')
            if (index+1)%25 == 0 or index+1 == len(rows):
                print(args.worker,index+1,'/',len(rows),flush=True)
    for name,c in totals.items():
        c['positives'] = c['tp']+c['fn']
        c['recall'] = c['tp']/c['positives'] if c['positives'] else None
        c['precision'] = c['tp']/(c['tp']+c['fp']) if c['tp']+c['fp'] else None
    save(args.out/f'{args.worker}.json', {'case':args.worker,'intra_op_threads':CASES[args.worker],
         'images':len(rows),'metrics':totals,'predictions_sha256':sha_bytes(output.read_bytes()),
         'model_sha256':sha_bytes(args.model.read_bytes()), 'providers':session.get_providers(),
         'environment':{'python':sys.version,'platform':platform.platform(),'onnxruntime':ort.__version__,
                        'numpy':np.__version__,'opencv':cv2.__version__},
         'completed_at':datetime.now(timezone.utc).isoformat()})


def main(args):
    args.out.mkdir(parents=True, exist_ok=False)
    manifest_path = args.package/'evaluation_manifest.json'
    manifest = load(manifest_path)
    if len(manifest) != 208 or len({r['filename'] for r in manifest}) != 208:
        raise ValueError('Expected the frozen 208-image evaluation split')
    export_info = load(args.model.with_suffix('.export_info.json'))
    config = load(args.package/'inference_config.json')
    if sha_bytes(args.model.read_bytes()) != export_info['onnx_sha256']:
        raise ValueError('ONNX hash differs from export record')
    if export_info['pt_sha256'] != config['model_sha256']:
        raise ValueError('ONNX source checkpoint differs from Hào baseline')
    save(args.out/'evaluation_manifest.json',manifest)
    print('Verifying all evaluation image/label hashes and formats...',flush=True)
    cache = Path(tempfile.mkdtemp(prefix='ppe_onnx_recall_', dir='/private/tmp'))
    label_counts = {name:0 for name in NAMES}
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending = [pool.submit(read_pair,args.package,row,cache_write=cache) for row in manifest]
        for index,future in enumerate(as_completed(pending)):
            _,labels = future.result()
            for label in labels:
                label_counts[NAMES[label['class_id']]] += 1
            if (index+1)%25 == 0 or index+1 == len(manifest):
                print('Verified',index+1,'/',len(manifest),flush=True)
    if label_counts['no_helmet'] != 49 or label_counts['no_vest'] != 58:
        raise ValueError(f'Unexpected evaluation labels: {label_counts}')
    save(args.out/'protocol.json', {'command':sys.argv,'script_sha256':sha_bytes(Path(__file__).read_bytes()),
         'manifest_sha256':sha_bytes(manifest_path.read_bytes()), 'frozen_copy_sha256':sha_bytes((args.out/'evaluation_manifest.json').read_bytes()),
         'model':relative(args.model),'model_sha256':export_info['onnx_sha256'],'pt_sha256':export_info['pt_sha256'],
         'package':relative(args.package), 'cases':CASES,'confidence':args.conf,'nms_iou':args.nms_iou,
         'matching_iou':args.match_iou,'matching':'same-class descending IoU greedy one-to-one; index ties descending',
         'preprocessing':'square 640 letterbox, rounded padding, RGB FP32 NCHW /255; same tensor/NMS as speed harness',
         'box_mapping':'subtract integer left/top letterbox border, divide by isotropic gain, clip to original image',
         'runtime':'CPUExecutionProvider FP32, batch1, sequential, all graph optimizations, inter-op1, OpenCV1',
         'label_counts':label_counts,'hash_validation':'all 208 source images and labels checked before inference; byte-identical temporary copies rechecked in each worker',
         'temporary_input_cache':str(cache),'cache_note':'verified original encoded bytes staged outside cloud-backed workspace; no image or label transformation',
         'quality_acceptance':'pending team agreement; received criteria are PROPOSED','speed_measurement':False})
    for case in CASES:
        command = [sys.executable,str(Path(__file__).resolve()),'--worker',case,'--out',str(args.out),
                   '--package',str(args.package),'--model',str(args.model),'--conf',str(args.conf),
                   '--cache',str(cache),
                   '--nms-iou',str(args.nms_iou),'--match-iou',str(args.match_iou)]
        print('Running',case,'sequentially in a fresh process...',flush=True)
        with (args.out/f'{case}_stdout.log').open('x') as log:
            subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
    before,after = [load(args.out/f'{case}.json') for case in CASES]
    if before['model_sha256'] != after['model_sha256'] or before['model_sha256'] != export_info['onnx_sha256']:
        raise ValueError('Checkpoint changed between configurations')
    if before['environment'] != after['environment']:
        raise ValueError('Software environment changed between configurations')
    comparison = []
    for name in ['no_helmet','no_vest']:
        a,b = before['metrics'][name],after['metrics'][name]
        comparison.append({'class':name,'positives':a['positives'],'baseline':a,'candidate':b,
                           'delta_pp':100*(b['recall']-a['recall']) if a['recall'] is not None else None,
                           'decision':'pending team agreement on limits'})
    identical = (args.out/'baseline_auto_predictions.jsonl').read_bytes() == (args.out/'candidate_threads4_predictions.jsonl').read_bytes()
    result={'images':208,'comparison':comparison,'predictions_identical':identical,
            'acceptance':'pending team agreement','scope':'Recall against original research labels; known annotation issues; previously reviewed test split; Mac software result.'}
    save(args.out/'comparison.json',result)
    args.docs_out.mkdir(parents=True,exist_ok=True)
    raw = os.path.relpath(args.out,args.docs_out)
    md = '# Paired ONNX recall — 208-image evaluation split\n\n'
    md += f'[Raw protocol, file hashes, predictions and counts]({raw}/). No new speed benchmark was run.\n\n'
    md += '| Class | Positives | Baseline TP / FN | Candidate TP / FN | Baseline recall | Candidate recall | Change (pp) |\n|---|---:|---:|---:|---:|---:|---:|\n'
    latex = '\\begin{tabular}{lrrr}\n\\hline\nClass & Baseline recall & Candidate recall & Change (pp) \\\\\n\\hline\n'
    for row in comparison:
        a,b=row['baseline'],row['candidate'];name=row['class']
        md += f'| {name} | {row["positives"]} | {a["tp"]} / {a["fn"]} | {b["tp"]} / {b["fn"]} | {100*a["recall"]:.2f}% | {100*b["recall"]:.2f}% | {row["delta_pp"]:+.2f} |\n'
        escaped=name.replace('_','\\_')
        latex += f'{escaped} & {100*a["recall"]:.2f}\\% & {100*b["recall"]:.2f}\\% & {row["delta_pp"]:+.2f} \\\\\n'
    md += f'\nConfidence {args.conf}, NMS IoU {args.nms_iou}, matching IoU {args.match_iou}; same five-class FP32 ONNX checkpoint, CPUExecutionProvider, batch 1, square 640, identical preprocessing/evaluator. Baseline automatic intra-op threads; candidate four threads. Both run sequentially in fresh processes. Prediction logs identical: **{identical}**.\n\n'
    md += 'Acceptance remains **pending**: the sender\'s per-class zero-recall-drop limits are proposed, not team-approved. These are research-label regression results, not an independent annotation audit or deployment-safety validation. The existing speed experiment found a 2.93% lower pooled mean latency but larger between-block drift, so no reliable speed benefit is established.\n'
    latex += '\\hline\n\\end{tabular}\n'
    latex += '\nThe paired ONNX evaluation used the same 208 labeled images, confidence 0.176176, NMS IoU 0.7 and same-class one-to-one matching at IoU 0.5. Only intra-operator threads changed from automatic to four. Quality acceptance remains pending team agreement on the proposed limits. Known annotation errors and prior test inspection limit these Mac software research results; they do not establish deployment suitability.\n'
    (args.docs_out/'RESULTS.md').write_text(md)
    (args.docs_out/'recall.tex').write_text(latex)
    print(md,flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--package',type=Path,default=ROOT/'team_exchange/incoming/quoc_hao/hao_week7_9_20261112/handoff')
    parser.add_argument('--model',type=Path,default=ROOT/'models/yolo11n/yolo11n_best.onnx')
    parser.add_argument('--docs-out',type=Path)
    parser.add_argument('--worker',choices=CASES)
    parser.add_argument('--cache',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--conf',type=float,default=CONF)
    parser.add_argument('--nms-iou',type=float,default=.7)
    parser.add_argument('--match-iou',type=float,default=.5)
    args=parser.parse_args()
    for key in ['out','package','model']:
        setattr(args,key,getattr(args,key).resolve())
    args.docs_out=(args.docs_out or ROOT/'docs/benchmarks'/args.out.name).resolve()
    if not all(0<=v<=1 for v in [args.conf,args.nms_iou,args.match_iou]):
        parser.error('Thresholds must be in [0,1]')
    worker(args) if args.worker else main(args)
