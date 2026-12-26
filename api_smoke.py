"""Smoke-test the API, static page and key interactions on real local HTTP servers."""
import subprocess,sys,time,json,urllib.request
from pathlib import Path
root=Path(__file__).parent
services=[('cloudscope',8000),('pulsegrid',8001),('docatlas',8002),('eventflow',8003)]
processes=[];results=[]
def request(port,path,method='GET',payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(f'http://127.0.0.1:{port}'+path,method=method,data=data,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as r:
        return r.read().decode() if 'text/html' in r.headers.get('Content-Type','') else json.load(r)
try:
    for name,port in services:processes.append(subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port)],cwd=root/name,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
    for name,port in services:
        for _ in range(100):
            try:assert '<html' in request(port,'/');break
            except Exception:time.sleep(.2)
        else:raise RuntimeError('Server did not start: '+name)
        if name=='cloudscope':
            r=request(port,'/api/detect');assert r['boxes'] and r['metrics']['recall']>=.75
            assert len(request(port,'/api/benchmark'))==3
        elif name=='pulsegrid':
            assert request(port,'/api/check','POST')['ok']
            assert all(x['checks'][0]['ok'] for x in request(port,'/api/monitors'))
        elif name=='docatlas':
            assert request(port,'/api/search','POST',{'question':'Kafka consumer offsets'})['passages'][0]['id']=='streaming'
            assert len(request(port,'/api/evaluate'))==3
        else:
            assert request(port,'/api/ingest?n=1000','POST')['accepted']==1000
            assert request(port,'/api/summary')['events']>=1000
            assert len(request(port,'/api/benchmark'))==3
        results.append({'project':name,'http_and_api':'passed'})
finally:
    for p in processes:p.terminate()
    for p in processes:p.wait(timeout=10)
print(json.dumps(results,indent=2))
