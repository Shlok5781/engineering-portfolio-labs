import unittest
from engine import Index,DOCS,evaluate
class Tests(unittest.TestCase):
    def setUp(self):self.i=Index(DOCS)
    def test_keyword(self):self.assertEqual(self.i.search('RANSAC DBSCAN','bm25')[0]['id'],'geometry')
    def test_hybrid(self):self.assertEqual(self.i.search('Kafka consumer offsets','hybrid')[0]['id'],'streaming')
    def test_evaluation(self):
        for r in evaluate(self.i):self.assertTrue(0<=r['recall_at_3']<=1)
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):self.i.search('test','bad')
if __name__=='__main__':unittest.main()
