"""Read-only graph audit; requires onnx. Does not export/overwrite checkpoints."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import onnx

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'experiments/week10/graph_audit_20261119.json')
    args = parser.parse_args()
    result = {'inspection_date':'2026-11-19', 'onnx_checker_version':onnx.__version__,
              'netron':'No screenshot or recorded interactive inspection found; not claimed completed.', 'models':[]}
    for name in ['yolo11n', 'yolo26n']:
        path = ROOT / f'models/{name}/{name}_best.onnx'
        model = onnx.load(str(path))
        onnx.checker.check_model(model)
        def info(t):
            return dict(name=t.name, dtype=onnx.TensorProto.DataType.Name(t.type.tensor_type.elem_type),
                        shape=[d.dim_value if d.HasField('dim_value') else d.dim_param for d in t.type.tensor_type.shape.dim])
        record = dict(model=name, source_pt=str(path.with_suffix('.pt').relative_to(ROOT)), onnx_file=str(path.relative_to(ROOT)),
                      bytes=path.stat().st_size, mib=path.stat().st_size/2**20,
                      sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                      pt_sha256=hashlib.sha256(path.with_suffix('.pt').read_bytes()).hexdigest(),
                      opsets=[dict(domain=x.domain, version=x.version) for x in model.opset_import],
                      ir_version=model.ir_version, producer=model.producer_name, producer_version=model.producer_version,
                      inputs=[info(t) for t in model.graph.input], outputs=[info(t) for t in model.graph.output],
                      nodes=len(model.graph.node), operators=dict(Counter(n.op_type for n in model.graph.node)),
                      initializer_types=dict(Counter(onnx.TensorProto.DataType.Name(t.data_type) for t in model.graph.initializer)),
                      metadata={x.key:x.value for x in model.metadata_props}, checker='passed')
        sidecar = json.loads(path.with_suffix('.export_info.json').read_text())
        assert record['sha256'] == sidecar['onnx_sha256'] and record['pt_sha256'] == sidecar['pt_sha256']
        assert record['inputs'][0]['shape'] == [1,3,640,640] and record['inputs'][0]['dtype'] == 'FLOAT'
        result['models'].append(record)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
