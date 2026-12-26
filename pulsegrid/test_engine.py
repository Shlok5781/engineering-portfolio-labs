import unittest,tempfile,asyncio
import httpx
from engine import Store,probe,cycle
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.s=Store(self.tmp.name+'/test.db')
    def tearDown(self):self.tmp.cleanup()
    def test_metrics(self):
        mid=self.s.add('api','http://example.test');self.s.record(mid,True,20,200);self.s.record(mid,False,70,503)
        d=self.s.detail(mid);self.assertEqual(d['uptime'],50);self.assertEqual(d['p95'],70)
    def test_bad_url(self):
        with self.assertRaises(ValueError):self.s.add('bad','file:///etc/passwd')
    def test_cycle(self):
        m=self.s.add('api','http://example.test')
        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(lambda req:httpx.Response(200))) as client:await cycle(self.s,client)
        asyncio.run(run());self.assertEqual(self.s.detail(m)['uptime'],100)
    def test_error(self):
        async def run():
            def handler(r):raise httpx.ConnectError('offline')
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:return await probe(c,'http://test')
        self.assertFalse(asyncio.run(run())[0])
if __name__=='__main__':unittest.main()
