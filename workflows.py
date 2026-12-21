from collections import Counter
from threading import Lock
from time import perf_counter
from fastapi import HTTPException,Request
from pydantic import BaseModel,Field
from uuid import uuid4
import asyncio

class Template(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    instruction:str=Field(min_length=1,max_length=2000)

class RunTemplate(BaseModel):
    input:str=Field(min_length=1,max_length=5000)
    max_tokens:int=Field(default=128,ge=1,le=512)

class Batch(BaseModel):
    prompts:list[str]=Field(min_length=1,max_length=8)
    max_tokens:int=Field(default=128,ge=1,le=512)

def install_workflows(app,authorize,generate,Prompt):
    templates={}
    counts=Counter()
    lock=Lock()
    semaphore=asyncio.Semaphore(2)
    async def invoke(prompt,max_tokens,request):
        if not prompt.strip() or len(prompt)>8000:raise HTTPException(422,"Invalid prompt size")
        start=perf_counter()
        try:
            async with semaphore:
                result=await generate(Prompt(prompt=prompt,max_tokens=max_tokens),request)
            with lock:counts["success"]+=1
            return result
        except HTTPException:
            with lock:counts["failed"]+=1
            raise
        finally:
            with lock:counts["duration_ms"]+=round((perf_counter()-start)*1000)
    @app.post("/templates",status_code=201)
    def create(item:Template,request:Request):
        authorize(request)
        with lock:
            if len(templates)>=100:raise HTTPException(409,"Template limit reached")
            ident=uuid4().hex
            templates[ident]=item.model_dump()
            return {"id":ident,**templates[ident]}
    @app.get("/templates")
    def listing(request:Request):
        authorize(request)
        with lock:return [{"id":i,**t} for i,t in templates.items()]
    @app.post("/templates/{ident}/run")
    async def run(ident:str,item:RunTemplate,request:Request):
        authorize(request)
        with lock:template=templates.get(ident)
        if template is None:raise HTTPException(404,"Template not found")
        return await invoke(template["instruction"]+"\n\nInput:\n"+item.input,item.max_tokens,request)
    @app.post("/batch")
    async def batch(item:Batch,request:Request):
        authorize(request)
        async def one(i,p):
            try:return {"index":i,"result":await invoke(p,item.max_tokens,request)}
            except HTTPException as e:return {"index":i,"error":e.detail,"status":e.status_code}
        return {"items":await asyncio.gather(*(one(i,p) for i,p in enumerate(item.prompts)))}
    @app.get("/workflow/metrics")
    def metrics(request:Request):
        authorize(request)
        with lock:
            total=counts["success"]+counts["failed"]
            return {"requests":total,"success":counts["success"],"failed":counts["failed"],
                    "average_ms":round(counts["duration_ms"]/total,2) if total else 0,"templates":len(templates)}
