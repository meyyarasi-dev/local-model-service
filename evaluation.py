from time import perf_counter
from fastapi import Request
from pydantic import BaseModel,Field

class Case(BaseModel):
    prompt:str=Field(min_length=1,max_length=4000)
    contains:str=Field(min_length=1,max_length=200)
class Suite(BaseModel):
    cases:list[Case]=Field(min_length=1,max_length=10)

def install_evaluation(app,authorize,generate,Prompt):
    @app.post("/evaluations")
    async def evaluate(p:Suite,request:Request):
        authorize(request)
        rows=[]
        for case in p.cases:
            start=perf_counter()
            result=await generate(Prompt(prompt=case.prompt),request)
            # Dry-run is not a real evaluation.
            passed=None if result["mode"]=="dry-run" else case.contains.casefold() in result["response"].casefold()
            rows.append({"expected":case.contains,"passed":passed,"mode":result["mode"],"latency_ms":round((perf_counter()-start)*1000,2)})
        return {"cases":rows,"passed":sum(r["passed"] is True for r in rows),"evaluated":sum(r["passed"] is not None for r in rows)}
