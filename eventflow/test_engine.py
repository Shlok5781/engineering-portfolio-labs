import unittest
from engine import Pipeline,synthetic
class Tests(unittest.TestCase):
    def setUp(self):self.p=Pipeline(':memory:')
    def tearDown(self):self.p.db.close()
    def test_ingest(self):
        r=self.p.ingest(synthetic(1000));self.assertEqual(r['accepted'],1000);self.assertEqual(self.p.summary()['events'],1000)
    def test_idempotent(self):
        self.p.ingest(synthetic(10));r=self.p.ingest(synthetic(10));self.assertEqual(r['duplicates'],10)
    def test_late(self):
        self.p.ingest(synthetic(1,start=1000));self.assertEqual(self.p.ingest(synthetic(1,start=0,prefix='other'))['late'],1)
    def test_aggregate(self):
        self.p.ingest(synthetic(200));self.assertEqual(sum(x['events'] for x in self.p.summary()['categories']),200)
if __name__=='__main__':unittest.main()
