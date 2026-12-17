import unittest, math, sys, pathlib, threading, urllib.request, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import gateway as g

def req(): return {'state':'课程保证就业','questions':[{'id':'claim_risk','type':'noul','instruction':'是否承诺','options':['yes','no']}]}
class Tests(unittest.TestCase):
    def test_valid(self): self.assertEqual(g.decide(req(),False)['answers'][0]['selected'],'yes')
    def test_no_execution(self): self.assertFalse(g.decide(req(),False)['answers'][0]['execution_authorized'])
    def test_duplicate(self):
        r=req(); r['questions']*=2
        with self.assertRaises(ValueError): g.validate(r)
    def test_unsupported(self):
        r=req(); r['questions'][0]['type']='locate'
        with self.assertRaises(ValueError): g.validate(r)
    def test_provider(self):
        r=req(); r['provider']='real'
        with self.assertRaises(ValueError): g.validate(r)
    def test_nan(self):
        with self.assertRaises(ValueError): g.validate_probs(['a','b'],{'a':math.nan,'b':1})
    def test_sum(self):
        with self.assertRaises(ValueError): g.validate_probs(['a','b'],{'a':.9,'b':.9})
    def test_mismatch(self):
        with self.assertRaises(ValueError): g.validate_probs(['a','b'],{'a':1})
    def test_deny(self): self.assertEqual(g.policy({'a':.95,'b':.05}),'deny')
    def test_uncalibrated(self): self.assertEqual(g.policy({'a':.95,'b':.05},authorized=True),'review')
    def test_highrisk(self): self.assertEqual(g.policy({'a':.95,'b':.05},authorized=True,calibrated=True,high_risk=True),'review')
    def test_candidate(self): self.assertEqual(g.policy({'a':.95,'b':.05},authorized=True,calibrated=True),'candidate')
    def test_http(self):
        s=g.ThreadingHTTPServer(('127.0.0.1',0),g.Handler); t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            base=f'http://127.0.0.1:{s.server_port}'
            with urllib.request.urlopen(base+'/health') as r: self.assertEqual(json.load(r)['mode'],'simulation')
            with urllib.request.urlopen(base+'/') as r: self.assertIn(b'Decision Harness',r.read())
            for path,payload in [('/decide',req()),('/geo/review',{'article':'课程保证就业','keyword':'职业教育'})]:
                with urllib.request.urlopen(urllib.request.Request(base+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})) as r: self.assertEqual(json.load(r)['mode'],'simulation')
        finally: s.shutdown();s.server_close();t.join()
if __name__=='__main__': unittest.main()
