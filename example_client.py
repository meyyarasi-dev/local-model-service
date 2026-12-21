"""Run against a locally started application; creates only demonstration data."""
import os,json,time
import httpx

def show(data):
    print(json.dumps(data,indent=2,ensure_ascii=False))

def main():
    base=os.getenv("APP_URL","http://127.0.0.1:8000")
    with httpx.Client(base_url=base,timeout=70,headers={"x-api-key":os.environ["MODEL_API_KEY"]}) as client:
        def get(path):
            r=client.get(path);r.raise_for_status();return r.json()
        def post(path,payload=None):
            r=client.post(path,json=payload);r.raise_for_status();return r.json()
        i=post("/sessions",{"title":"Local study","instruction":"Explain technical concepts briefly."})["id"]
        show(post(f"/sessions/{i}/messages",{"message":"What is an API?"}))
        show(get(f"/sessions/{i}"))
        show(post("/evaluations",{"cases":[{"prompt":"Explain SQLite","contains":"database"}]}))

if __name__=="__main__":
    main()
