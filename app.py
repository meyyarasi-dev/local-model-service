import os,secrets
from urllib.parse import urlsplit
import httpx
from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field
class Prompt(BaseModel):
    prompt:str=Field(min_length=1,max_length=8000)
    max_tokens:int=Field(default=128,ge=1,le=512)
def create_app(transport=None,base=None,token=None,dry=None):
    app=FastAPI(title="Local Model Service")
    base=base or os.getenv("LOCAL_MODEL_URL","http://127.0.0.1:11434")
    parsed=urlsplit(base)
    if parsed.scheme!="http" or parsed.hostname not in {"127.0.0.1","localhost","::1"} or parsed.username or parsed.password or parsed.query or parsed.fragment:raise ValueError("Only loopback model endpoints allowed")
    model=os.getenv("MODEL_NAME","llama3.2")
    dry=(os.getenv("DRY_RUN")=="1") if dry is None else dry
    token=token or os.getenv("MODEL_API_KEY") or secrets.token_urlsafe(32)
    def authorize(req):
        if not secrets.compare_digest(req.headers.get("x-api-key",""),token):raise HTTPException(401,"Invalid API key")
    @app.get("/health")
    async def health():return {"status":"ok","mode":"dry-run" if dry else "local","model":model}
    @app.get("/models")
    async def models(request:Request):
        authorize(request)
        if dry:return {"models":[],"mode":"dry-run"}
        try:
            async with httpx.AsyncClient(timeout=5,transport=transport) as c:
                r=await c.get(base.rstrip("/")+"/api/tags");r.raise_for_status();return r.json()
        except (httpx.HTTPError,ValueError):raise HTTPException(502,"Local model service unavailable")
    @app.post("/generate")
    async def generate(p:Prompt,request:Request):
        authorize(request)
        if dry:return {"response":"Dry-run: inference not performed.","mode":"dry-run","model":model}
        try:
            async with httpx.AsyncClient(timeout=60,transport=transport) as c:
                r=await c.post(base.rstrip("/")+"/api/generate",json={"model":model,"prompt":p.prompt,"stream":False,"options":{"num_predict":p.max_tokens}})
                r.raise_for_status();answer=r.json()["response"]
                if not isinstance(answer,str):raise ValueError("Invalid inference response")
        except httpx.TimeoutException:raise HTTPException(504,"Model timed out")
        except (httpx.HTTPError,ValueError,KeyError,TypeError):raise HTTPException(502,"Local model unavailable")
        return {"response":answer,"mode":"local","model":model}
    from workflows import install_workflows
    install_workflows(app,authorize,generate,Prompt)
    from conversation import install_conversation
    from evaluation import install_evaluation
    install_conversation(app,authorize,generate,Prompt)
    install_evaluation(app,authorize,generate,Prompt)
    return app
app=create_app()
