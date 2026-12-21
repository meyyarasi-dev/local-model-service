from uuid import uuid4
from threading import Lock
from fastapi import HTTPException,Request
from pydantic import BaseModel,Field
import asyncio

class Session(BaseModel):
    title:str=Field(min_length=1,max_length=100)
    instruction:str=Field(default="",max_length=1000)
class Turn(BaseModel):
    message:str=Field(min_length=1,max_length=2000)
    max_tokens:int=Field(default=128,ge=1,le=512)

def compose(instruction,messages,new,max_chars=7800):
    suffix="User: "+new+"\nAssistant:"
    head="Instruction: "+instruction+"\n" if instruction else ""
    history=[]
    for m in reversed(messages):
        line=m["role"]+": "+m["text"]+"\n"
        if len(head)+len(suffix)+sum(map(len,history))+len(line)>max_chars:break
        history.append(line)
    return head+"".join(reversed(history))+suffix

def install_conversation(app,authorize,generate,Prompt):
    sessions={};lock=Lock()
    @app.post("/sessions",status_code=201)
    def create(p:Session,request:Request):
        authorize(request)
        with lock:
            if len(sessions)>=100:raise HTTPException(409,"Session capacity reached")
            i=uuid4().hex;sessions[i]={**p.model_dump(),"messages":[],"busy":False}
        return {"id":i}
    def require(i):
        if i not in sessions:raise HTTPException(404,"Session not found")
        return sessions[i]
    @app.get("/sessions/{ident}")
    def get(ident:str,request:Request):
        authorize(request)
        with lock:
            s=require(ident);return {"title":s["title"],"messages":list(s["messages"]),"busy":s["busy"]}
    @app.post("/sessions/{ident}/messages")
    async def send(ident:str,p:Turn,request:Request):
        authorize(request)
        with lock:
            s=require(ident)
            if s["busy"]:raise HTTPException(409,"Session busy")
            s["busy"]=True
            prompt=compose(s["instruction"],s["messages"],p.message)
        try:
            result=await generate(Prompt(prompt=prompt,max_tokens=p.max_tokens),request)
            with lock:
                s["messages"]=(s["messages"]+[{"role":"User","text":p.message},{"role":"Assistant","text":result["response"][:8000]}])[-40:]
            return result
        finally:
            with lock:s["busy"]=False
    @app.delete("/sessions/{ident}")
    def remove(ident:str,request:Request):
        authorize(request)
        with lock:
            if require(ident)["busy"]:raise HTTPException(409,"Session busy")
            del sessions[ident];return {"deleted":True}
