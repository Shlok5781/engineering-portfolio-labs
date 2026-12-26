from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from engine import scene,detect,score,benchmark
app=FastAPI(title='CloudScope')
root=Path(__file__).parent
app.mount('/static',StaticFiles(directory=root/'static'),name='static')
@app.get('/')
def index():return FileResponse(root/'static/index.html')
@app.get('/api/detect')
def run(seed:int=17,voxel:float=Query(.13,ge=0,le=1),eps:float=Query(.55,gt=.05,le=2)):
    pts,truth=next(scene(seed));result=detect(pts,voxel,eps)
    result['metrics']=score([b['bounds'] for b in result['boxes']],truth)
    result['truth']=truth.tolist()
    return result
@app.get('/api/benchmark')
def bench():return benchmark(6)
