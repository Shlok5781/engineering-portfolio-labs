from pathlib import Path
from threading import Lock
from fastapi import FastAPI,Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import time,uuid
from engine import Pipeline,synthetic,benchmark
root=Path(__file__).parent;pipe=Pipeline(root/'events.db');guard=Lock()
app=FastAPI(title='EventFlow')
app.mount('/static',StaticFiles(directory=root/'static'),name='static')
@app.get('/')
def index():return FileResponse(root/'static/index.html')
@app.get('/api/summary')
def summary():
    with guard:return pipe.summary()
@app.post('/api/ingest')
def ingest(n:int=Query(1000,ge=1,le=50000)):
    with guard:
        # Maintain event-time order even across rapid repeated submissions.
        last=pipe.db.execute("SELECT value FROM state WHERE key='watermark_max'").fetchone()[0]
        return pipe.ingest(synthetic(n,seed=n,start=max(int(time.time()),last+1),prefix=uuid.uuid4().hex))
@app.get('/api/benchmark')
def bench():return benchmark()
