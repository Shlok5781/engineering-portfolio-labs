"""Event-time aggregation with idempotent inserts and a replayable local stream."""
import random,sqlite3,time
from collections import defaultdict
class Pipeline:
    def __init__(self,path):
        self.db=sqlite3.connect(path,check_same_thread=False);self.db.row_factory=sqlite3.Row
        self.db.executescript('''CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,ts INTEGER,category TEXT,value REAL);
        CREATE TABLE IF NOT EXISTS windows(bucket INTEGER,category TEXT,events INTEGER,total REAL,PRIMARY KEY(bucket,category));
        CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY,value INTEGER);
        INSERT OR IGNORE INTO state VALUES ('watermark_max',0);
        CREATE INDEX IF NOT EXISTS events_ts ON events(ts);''')
    def ingest(self,events,window=60,allowed_lateness=120):
        start=time.perf_counter()
        latest=self.db.execute("SELECT value FROM state WHERE key='watermark_max'").fetchone()[0]
        count=dupes=late=0;agg=defaultdict(lambda:[0,0.])
        with self.db:
            for e in events:
                ts=int(e['ts'])
                if ts<latest-allowed_lateness:late+=1;continue
                latest=max(latest,ts)
                cur=self.db.execute('INSERT OR IGNORE INTO events VALUES (?,?,?,?)',(e['id'],ts,e['category'],e['value']))
                if cur.rowcount==0:dupes+=1;continue
                count+=1;k=(ts//window*window,e['category']);agg[k][0]+=1;agg[k][1]+=float(e['value'])
            self.db.executemany('''INSERT INTO windows VALUES (?,?,?,?) ON CONFLICT(bucket,category)
                  DO UPDATE SET events=events+excluded.events,total=total+excluded.total''',[(b,c,n,v) for (b,c),(n,v) in agg.items()])
            self.db.execute("UPDATE state SET value=? WHERE key='watermark_max'",(latest,))
        ms=(time.perf_counter()-start)*1000
        return {'accepted':count,'duplicates':dupes,'late':late,'ms':round(ms,2),'rows_per_second':round(count/(ms/1000),1) if ms else 0}
    def summary(self):
        return {'events':self.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],'total':self.db.execute('SELECT COALESCE(SUM(value),0) FROM events').fetchone()[0],
        'windows':[dict(r) for r in self.db.execute('SELECT * FROM windows ORDER BY bucket DESC,category LIMIT 60')],
        'categories':[dict(r) for r in self.db.execute('SELECT category,SUM(events) as events,SUM(total) as total FROM windows GROUP BY category')]}
def synthetic(n,seed=7,start=1700000000,prefix='run'):
    rng=random.Random(seed)
    for i in range(n):
        yield {'id':f'{prefix}-{i}','ts':start+i//100,'category':rng.choice(['checkout','search','login','catalog']),'value':round(rng.uniform(1,150),2)}
def benchmark():
    results=[]
    for n in (1000,10000,50000):
        p=Pipeline(':memory:');r=p.ingest(synthetic(n));results.append({'input':n,**r});p.db.close()
    return results
