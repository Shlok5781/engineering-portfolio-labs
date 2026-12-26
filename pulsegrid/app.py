from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx,asyncio,sqlite3
from engine import Store,seed,cycle
root=Path(__file__).parent
store=Store(root/'monitor.db');seed(store)
app=FastAPI(title='PulseGrid (local demo)')
app.mount('/static',StaticFiles(directory=root/'static'),name='static')
lock=asyncio.Lock()
class Monitor(BaseModel):
    name:str
    url:str
@app.get('/')
def index():return FileResponse(root/'static/index.html')
@app.get('/api/monitors')
def monitors():return [{**m,**store.detail(m['id'],48)} for m in store.monitors()]
@app.post('/api/monitors')
def add(m:Monitor):
    try:return {'id':store.add(m.name,m.url)}
    except (ValueError,sqlite3.IntegrityError) as e:raise HTTPException(400,str(e))
@app.post('/api/check')
async def check():
    if lock.locked():raise HTTPException(409,'Probe cycle already running')
    async with lock:
        async with httpx.AsyncClient(timeout=3,follow_redirects=False,trust_env=False) as client:await cycle(store,client)
    return {'ok':True}
@app.get('/demo/{i}')
def demo(i:int):return {'service':i,'status':'ok'}
