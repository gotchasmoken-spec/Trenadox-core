import unittest
from inkcheck import compare,np
class Tests(unittest.TestCase):
    def setUp(self):
        self.m=np.ones((2,2),bool)
        self.t=np.array([0,0,1,1])
        self.a=np.array([.1,.8,.3,.9])
    def check(self,b):
        return compare(self.m,self.t,self.a,np.asarray(b))[0]
    def test_ties(self):
        self.assertEqual(self.check([.6,.6,.7,.8])[2]['FP'],0)
    def test_auc(self):
        self.assertEqual(self.check(self.a)[0]['auc'],.75)
    def test_mask(self):
        self.m[0,0]=False
        with self.assertRaises(ValueError):self.check(self.a)
    def test_nan(self):
        with self.assertRaises(ValueError):self.check([0,1,0,np.nan])
    def test_labels(self):
        self.t[:]=1
        with self.assertRaises(ValueError):self.check(self.a)
    def test_matrix(self):
        self.assertEqual(self.check(self.a.reshape(2,2))[1]['balanced'],.5)
    def test_counts(self):
        rng=np.random.default_rng(16)
        for i in range(100):
            self.a=rng.random(4)
            b=rng.integers(0,6,4)/5
            orig,_,cap=self.check(b)
            best=max(sum(b[2:]>=h) for h in [0,*b,2] if sum(b[:2]>=h)<=orig['FP'])
            self.assertEqual(cap['TP'],best)
            self.assertLessEqual(cap['FP'],orig['FP'])
            self.assertEqual(cap['TP']-orig['TP'],cap['recovered']-cap['lost'])
