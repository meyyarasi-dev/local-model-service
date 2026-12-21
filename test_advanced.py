import unittest,httpx,json
from fastapi.testclient import TestClient
from app import create_app
from conversation import compose
class ConversationTests(unittest.TestCase):
    def test_context_and_eval(self):
        prompts=[]
        def handler(r):
            prompts.append(json.loads(r.content)["prompt"])
            return httpx.Response(200,json={"response":"example result"})
        c=TestClient(create_app(token="k",dry=False,transport=httpx.MockTransport(handler)));h={"x-api-key":"k"}
        i=c.post("/sessions",headers=h,json={"title":"Study"}).json()["id"]
        c.post(f"/sessions/{i}/messages",headers=h,json={"message":"first question"})
        c.post(f"/sessions/{i}/messages",headers=h,json={"message":"second question"})
        self.assertIn("first question",prompts[1])
        self.assertEqual(len(c.get(f"/sessions/{i}",headers=h).json()["messages"]),4)
        self.assertEqual(c.post("/evaluations",headers=h,json={"cases":[{"prompt":"test","contains":"example"}]}).json()["passed"],1)
    def test_dry_run_never_passes_evaluation(self):
        c=TestClient(create_app(token="k",dry=True))
        r=c.post("/evaluations",headers={"x-api-key":"k"},json={"cases":[{"prompt":"test","contains":"Dry-run"}]}).json()
        self.assertEqual(r["evaluated"],0)
        self.assertLessEqual(len(compose("rules",[{"role":"User","text":"x"*3000}]*10,"next")),7800)
