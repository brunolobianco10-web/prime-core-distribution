import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from prime_core.__main__ import main

ROOT=Path(__file__).resolve().parents[1]
EXAMPLES=ROOT/'examples'
class CliTests(unittest.TestCase):
    def invoke(self,args):
        f=io.StringIO()
        with redirect_stdout(f):code=main(args)
        return code,json.loads(f.getvalue())
    def test_evaluate(self):
        code,r=self.invoke(['evaluate',str(EXAMPLES/'case_ptbr.json')]);self.assertEqual(code,0);self.assertTrue(r['human_review_required'])
    def test_partial(self):
        code,r=self.invoke(['scan',str(EXAMPLES/'feed_ok.xml'),str(EXAMPLES/'feed_bad.xml')]);self.assertEqual(code,2);self.assertEqual(r['status'],'partial_error')
    def test_failure(self):
        code,r=self.invoke(['scan',str(EXAMPLES/'feed_bad.xml')]);self.assertEqual(code,3);self.assertEqual(r['status'],'all_sources_failed')
    def test_missing_case(self):
        code,r=self.invoke(['evaluate',str(EXAMPLES/'nonexistent.json')]);self.assertEqual(code,2);self.assertEqual(r['status'],'invalid_input')
