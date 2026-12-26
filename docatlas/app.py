from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from engine import Index,DOCS,evaluate,answer
root=Path(__file__).parent;idx=Index(DOCS)
app=FastAPI(title='DocAtlas')
app.mount('/static',StaticFiles(directory=root/'static'),name='static')
class Request(BaseModel):
    question:str
    mode:str='hybrid'
    generate:bool=False
@app.get('/')
def index():return FileResponse(root/'static/index.html')
@app.post('/api/search')
def search(req:Request):
    try:results=idx.search(req.question,req.mode,3)
    except ValueError as e:raise HTTPException(400,str(e))
    output={'passages':results,'answer':None,'note':'Search-only mode; passages are original demo corpus excerpts.'}
    if req.generate:
        try:output['answer']=answer(req.question,results)
        except Exception:output['note']='Ollama unavailable; retrieved passages are still shown.'
    return output
@app.get('/api/evaluate')
def results():return evaluate(idx)
