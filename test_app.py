import unittest,httpx
from fastapi.testclient import TestClient
from app import create_app
class ModelTests(unittest.TestCase):
 def test_dry_run_and_auth(self):
  c=TestClient(create_app(token="test",dry=True)); payload={"prompt":"Explain caching"}
  self.assertEqual(c.post("/generate",json=payload).status_code,401)
  self.assertEqual(c.post("/generate",json=payload,headers={"x-api-key":"test"}).json()["mode"],"dry-run")
 def test_local_adapter(self):
  c=TestClient(create_app(token="test",dry=False,transport=httpx.MockTransport(lambda r:httpx.Response(200,json={"response":"A cache stores reusable results."}))))
  self.assertIn("cache",c.post("/generate",json={"prompt":"What is a cache?"},headers={"x-api-key":"test"}).json()["response"])
