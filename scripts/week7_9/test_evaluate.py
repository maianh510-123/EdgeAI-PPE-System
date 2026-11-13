"""Scoring/coordinate regression checks, including parity with the speed pipeline."""
import ast
import hashlib
from pathlib import Path
from types import SimpleNamespace
import unittest
import tempfile
import cv2
import numpy as np
from evaluate import preprocess, postprocess, original_coordinates, parse_labels, score, read_pair


class RecallEvaluationTests(unittest.TestCase):
    def test_staging_preserves_bytes_and_rejects_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cache=root/'cache';cache.mkdir()
            image=np.full((10,20,3),100,dtype=np.uint8)
            ok,encoded=cv2.imencode('.png',image);self.assertTrue(ok)
            data=encoded.tobytes();labels=b'1 .5 .5 .5 .5\n'
            (root/'image.png').write_bytes(data);(root/'labels.txt').write_bytes(labels)
            row={'package_image':'image.png','package_label':'labels.txt','filename':'image.png',
                 'image_sha256':hashlib.sha256(data).hexdigest(),'label_sha256':hashlib.sha256(labels).hexdigest(),'size':[20,10]}
            original,gt=read_pair(root,row,cache_write=cache)
            cached,cgt=read_pair(root,row,cache_read=cache)
            np.testing.assert_array_equal(original,cached);self.assertEqual(gt,cgt)
            (cache/('label_'+row['label_sha256'])).write_bytes(b'corrupted')
            with self.assertRaises(ValueError):read_pair(root,row,cache_read=cache)

    def test_nms_same_class_and_different_class(self):
        raw=np.zeros((1,9,8400),dtype=np.float32)
        raw[0,:4,:3]=np.array([[100,100,100],[100,100,100],[40,40,40],[40,40,40]])
        raw[0,5,0]=.9
        raw[0,5,1]=.8
        raw[0,8,2]=.85
        detections=postprocess(raw,.17617617617617617,.7)
        self.assertEqual(detections[:,5].tolist(),[1,4])

    def test_speed_harness_tensor_and_nms_parity(self):
        tree=ast.parse(Path(__file__).with_name('benchmark.py').read_text())
        worker=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='worker')
        functions=[n for n in worker.body if isinstance(n,ast.FunctionDef) and n.name in ['preprocess','postprocess']]
        scope={'cv2':cv2,'np':np,'args':SimpleNamespace(conf=.17617617617617617,iou=.7)}
        exec(compile(ast.Module(body=functions,type_ignores=[]),'<speed-pipeline-reference>','exec'),scope)
        rng=np.random.default_rng(9)
        for shape in [(335,751,3),(800,300,3),(640,640,3)]:
            image=rng.integers(0,256,shape,dtype=np.uint8)
            np.testing.assert_array_equal(preprocess(image)[0],scope['preprocess'](image))
        raw=np.zeros((1,9,8400),dtype=np.float32)
        raw[0,:4,:50]=rng.uniform(1,500,(4,50))
        raw[0,4:,:50]=rng.uniform(0,1,(5,50))
        np.testing.assert_array_equal(postprocess(raw,.17617617617617617,.7),scope['postprocess'](raw))

    def test_box_mapping_and_clipping(self):
        detections=np.array([[80,200,240,360,.9,1],[-10,-10,700,700,.8,4]],dtype=np.float32)
        mapped=original_coordinates(detections,.8,(0,160),800,400)
        np.testing.assert_allclose(mapped[0]['bbox'],[100,50,300,250])
        np.testing.assert_allclose(mapped[1]['bbox'],[0,0,800,400])

    def test_one_to_one_and_class_isolation(self):
        labels=[{'class_id':1,'bbox':[0,0,10,10]}, {'class_id':4,'bbox':[20,20,30,30]}]
        pred=[{'class_id':1,'bbox':[0,0,10,10]}, {'class_id':1,'bbox':[0,0,10,10]},
              {'class_id':1,'bbox':[20,20,30,30]}]
        counts,matches=score(labels,pred,.5)
        self.assertEqual(len(matches),1)
        self.assertEqual(counts['no_helmet'],{'tp':1,'fp':2,'fn':0})
        self.assertEqual(counts['no_vest'],{'tp':0,'fp':0,'fn':1})

    def test_match_threshold_is_inclusive(self):
        labels=[{'class_id':1,'bbox':[0,0,10,10]}]
        preds=[{'class_id':1,'bbox':[0,0,5,10]}]
        self.assertEqual(score(labels,preds,.5)[0]['no_helmet']['tp'],1)
        self.assertEqual(score(labels,preds,.5001)[0]['no_helmet']['fn'],1)

    def test_label_validation_and_geometry(self):
        self.assertEqual(parse_labels(b'1 0.5 0.5 0.5 0.5',100,200),
                         [{'class_id':1,'bbox':[25,50,75,150]}])
        for invalid in [b'7 .5 .5 .1 .1',b'1 .5 .5 0 .1',b'1 nan .5 .1 .1']:
            with self.assertRaises(ValueError):
                parse_labels(invalid,100,200)


if __name__ == '__main__':
    unittest.main()
