import unittest
from fastapi.testclient import TestClient
from app import create_app
class WorkflowTests(unittest.TestCase):
 def test_template_and_batch(self):
  c=TestClient(create_app(token="k",dry=True));h={"x-api-key":"k"}
  self.assertEqual(c.get("/templates").status_code,401)
  ident=c.post("/templates",json={"name":"Review","instruction":"Review the input"},headers=h).json()["id"]
  self.assertEqual(c.post(f"/templates/{ident}/run",json={"input":"example"},headers=h).json()["mode"],"dry-run")
  items=c.post("/batch",json={"prompts":["hello","   ","world"]},headers=h).json()["items"]
  self.assertEqual(len(items),3);self.assertEqual(items[1]["status"],422)
  self.assertEqual(c.get("/workflow/metrics",headers=h).json()["success"],3)
 def test_missing_template(self):
  c=TestClient(create_app(token="k",dry=True))
  self.assertEqual(c.post("/templates/missing/run",headers={"x-api-key":"k"},json={"input":"x"}).status_code,404)
