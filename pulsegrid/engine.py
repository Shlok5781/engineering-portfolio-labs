"""Monitor storage and concurrent probe scheduler. Local SQLite baseline."""
import sqlite3,time,asyncio,ipaddress
from urllib.parse import urlsplit
import httpx
from pathlib import Path
class Store:
    def __init__(self,path):
        self.path=str(path)
        with self.connect() as db:
            db.executescript("""CREATE TABLE IF NOT EXISTS monitors(id INTEGER PRIMARY KEY,name TEXT NOT NULL,url TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY,monitor_id INTEGER NOT NULL REFERENCES monitors(id),ts REAL NOT NULL,ok INTEGER NOT NULL,latency REAL NOT NULL,status INTEGER);
            CREATE INDEX IF NOT EXISTS check_monitor_ts ON checks(monitor_id,ts DESC);""")
    def connect(self):
        db=sqlite3.connect(self.path,timeout=10);db.row_factory=sqlite3.Row;db.execute('PRAGMA foreign_keys=ON');return db
    def add(self,name,url):
        u=urlsplit(url)
        if u.scheme not in ['http','https'] or not u.hostname or u.username or u.password:raise ValueError('Enter a valid HTTP(S) URL')
        with self.connect() as db:
            cur=db.execute('INSERT INTO monitors(name,url) VALUES (?,?)',(name,url));return cur.lastrowid
    def record(self,mid,ok,latency,status,ts=None):
        with self.connect() as db:db.execute('INSERT INTO checks(monitor_id,ts,ok,latency,status) VALUES (?,?,?,?,?)',(mid,time.time() if ts is None else ts,int(ok),latency,status))
    def monitors(self):
        with self.connect() as db:return [dict(x) for x in db.execute('SELECT * FROM monitors ORDER BY id')]
    def detail(self,mid,limit=100):
        with self.connect() as db:rs=[dict(x) for x in db.execute('SELECT * FROM checks WHERE monitor_id=? ORDER BY ts DESC,id DESC LIMIT ?',(mid,limit))]
        lat=sorted(x['latency'] for x in rs)
        return {'checks':rs,'uptime':round(100*sum(x['ok'] for x in rs)/len(rs),2) if rs else None,'p95':lat[max(0,__import__('math').ceil(.95*len(lat))-1)] if lat else None}
async def probe(client,url):
    start=time.perf_counter()
    try:
        async with client.stream('GET',url) as response:status=response.status_code
        return (200<=status<400,round((time.perf_counter()-start)*1000,2),status)
    except httpx.HTTPError:return (False,round((time.perf_counter()-start)*1000,2),None)
async def cycle(store,client,concurrency=8):
    sem=asyncio.Semaphore(concurrency)
    async def one(m):
        async with sem:
            result=await probe(client,m['url']);store.record(m['id'],*result)
    await asyncio.gather(*(one(m) for m in store.monitors()))
def seed(store):
    if store.monitors():return
    import random
    rng=random.Random(12)
    for i,n in enumerate(['Demo API','Demo Database','Demo Worker']):
        mid=store.add(n,f'http://127.0.0.1:8001/demo/{i}')
        for j in range(48):
            ok=rng.random()>(.02+.03*i)
            store.record(mid,ok,round(rng.uniform(35,100)+i*35+(300 if not ok else 0),2),200 if ok else 503,time.time()-(48-j)*60)
