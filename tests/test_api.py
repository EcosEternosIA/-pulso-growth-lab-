"""API integration tests against a real local ephemeral HTTP server."""
import json
import os
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from backend import server
from backend.generate_demo import create_rows,HEADERS
from tests.test_metrics import make_csv

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.runtime=patch.object(server,'RUNTIME',Path(cls.temp.name));cls.runtime.start()
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),server.AppHandler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.runtime.stop();cls.temp.cleanup()
    def api(self,path,data=None,headers=None):
        body=json.dumps(data).encode() if data is not None else None
        h={'Content-Type':'application/json',**(headers or {})}
        req=urllib.request.Request(self.url+path,data=body,headers=h,method='POST' if data is not None else 'GET')
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:return e.code,json.loads(e.read().decode())
    def test_health(self):
        status,payload=self.api('/api/health');self.assertEqual(status,200);self.assertFalse(payload['slack_configured'])
    def test_static_index(self):
        with urllib.request.urlopen(self.url+'/',timeout=5) as r:self.assertIn(b'PULSO',r.read())
    def test_path_traversal_blocked(self):
        code,_=self.api('/../../backend/server.py');self.assertEqual(code,404)
    def test_dashboard(self):
        code,result=self.api('/api/dashboard?market=ES-CO');self.assertEqual(code,200);self.assertEqual(result['meta']['market'],'ES-CO')
    def test_invalid_market(self):
        code,_=self.api('/api/dashboard?market=N/A');self.assertEqual(code,400)
    def test_invalid_experiment(self):
        code,_=self.api('/api/experiment?id=EXP-999');self.assertEqual(code,400)
    def test_valid_experiment(self):
        code,result=self.api('/api/experiment?id=EXP-101&market=PT-BR');self.assertEqual(code,200);self.assertLess(result['cpa_change'],0)
    def test_ai_fallback(self):
        with patch.dict(os.environ,{'ENABLE_OPENAI':'0'},clear=False):
            code,result=self.api('/api/ai/brief',{'market':'PT-BR','variant':'B'});self.assertEqual(code,200);self.assertEqual(result['mode'],'rules_engine')
    def test_alert_preview(self):
        code,result=self.api('/api/alerts');self.assertEqual(code,200);self.assertTrue(result['never_sent_automatically'])
    def test_notifications_disabled(self):
        with patch.dict(os.environ,{'ENABLE_SLACK_SEND':'0'},clear=False):
            code,result=self.api('/api/alerts/send',{'experiment_id':'EXP-103'});self.assertEqual(code,403)
    def test_demo_cta_separate(self):
        code,result=self.api('/api/demo-event',{'event':'cta_click','market':'ES-MX','variant':'B'});self.assertEqual(code,200);self.assertFalse(result['dataset_affected'])
    def test_import_and_provenance(self):
        csv=make_csv(create_rows()[:2],cols=HEADERS)
        code,result=self.api('/api/import',{'csv':csv,'filename':'demo.csv'});self.assertEqual(code,200);self.assertEqual(result['rows'],2)
        code,loaded=self.api('/api/dashboard?market=ALL&dataset=uploaded');self.assertEqual(code,200);self.assertIn('UNVERIFIED',loaded['meta']['data_label'])
    def test_audit_records_import(self):
        self.api('/api/import',{'csv':make_csv(create_rows()[:1]),'filename':'audit.csv'})
        code,data=self.api('/api/audit');self.assertEqual(code,200);self.assertTrue(any(x['event']=='csv_imported' for x in data['events']))
    def test_approval_only_local(self):
        code,r=self.api('/api/decision',{'experiment_id':'EXP-101','market':'ES-CO','variant':'B','note':'Check data guardrails'})
        self.assertEqual(code,200);self.assertTrue(r['no_external_change'])
    def test_optional_admin_token(self):
        with patch.dict(os.environ,{'PULSO_ADMIN_TOKEN':'secret_for_test'}):
            code,r=self.api('/api/decision',{'experiment_id':'EXP-101','market':'ALL','variant':'A'})
            self.assertEqual(code,403)
            code,r=self.api('/api/decision',{'experiment_id':'EXP-101','market':'ALL','variant':'A'},headers={'X-Admin-Token':'secret_for_test'})
            self.assertEqual(code,200)
    def test_reject_invalid_csv(self):
        code,r=self.api('/api/import',{'csv':'bad,data\n1,2'});self.assertEqual(code,400)
    def test_reject_empty_body(self):
        code,r=self.api('/api/nonexistent',{});self.assertEqual(code,404)

if __name__=='__main__':unittest.main()
