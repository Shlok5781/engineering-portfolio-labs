import unittest
import numpy as np
from engine import scene,detect,score,iou,voxel
class Tests(unittest.TestCase):
    def test_iou(self):self.assertAlmostEqual(iou([0,0,0,1,1,1],[0,0,0,1,1,1]),1)
    def test_iou_separate(self):self.assertEqual(iou([0,0,0,1,1,1],[2,2,2,3,3,3]),0)
    def test_voxel(self):self.assertEqual(len(voxel(np.array([[0.,0,0],[.01,0,0]]),.1)),1)
    def test_scene(self):
        pts,truth=next(scene());r=detect(pts)
        self.assertGreaterEqual(score([b['bounds'] for b in r['boxes']],truth)['recall'],.75)
        self.assertLessEqual(r['sampled'],r['input'])
    def test_empty(self):self.assertEqual(detect(np.empty((0,3)))['boxes'],[])
if __name__=='__main__':unittest.main()
