"""Customer CLI journeys through a strict legacy redirected output boundary."""
from pathlib import Path
import json,os,subprocess,sys,tempfile,unittest
SCRIPTS=Path(os.environ.get('ARCWEFT_TEST_SCRIPTS',str(Path(__file__).resolve().parents[1])))
class CliTransportTests(unittest.TestCase):
    def run_cli(self,name,*args):
        env=os.environ.copy();env['PYTHONUTF8']='0';env['PYTHONIOENCODING']='cp1252:strict'
        return subprocess.run([sys.executable,'-B',str(SCRIPTS/name),*map(str,args)],env=env,capture_output=True,timeout=30)
    def root(self):
        directory=tempfile.TemporaryDirectory(prefix='arcweft-cli-');self.addCleanup(directory.cleanup)
        root=Path(directory.name);self.assertEqual(root.resolve().parent,Path(tempfile.gettempdir()).resolve());return root
    def graph(self,root,reference=False):
        document={'format':'cd-token-handoff/v1','source_revision':'Camera — カメラ 🧽','active_set_order':['camera'],'sets':{'camera':{'color':{'text':{'$type':'color','$value':'#F5E6C5'},'label':{'$type':'color','$value':'{color.未知}' if reference else '{color.text}'}}}}}
        path=root/'tokens.json';path.write_text(json.dumps(document,ensure_ascii=False),encoding='utf-8');return path,document
    def test_valid_multilingual_graph_and_literal_utf8_files(self):
        root=self.root();path,original=self.graph(root);output=root/'result.json';roundtrip=root/'original.json'
        r=self.run_cli('token_graph.py',path,'--output',output,'--roundtrip',roundtrip)
        self.assertEqual(r.returncode,0,(r.stdout,r.stderr));self.assertEqual(r.stderr,b'');self.assertTrue(r.stdout.isascii());value=json.loads(r.stdout)
        self.assertEqual(value['graph_status'],'resolved');self.assertEqual(value['document'],original);self.assertEqual(value,json.loads(output.read_text(encoding='utf-8')));self.assertEqual(original,json.loads(roundtrip.read_text(encoding='utf-8')))
        self.assertIn('カメラ'.encode(),output.read_bytes());self.assertIn('カメラ'.encode(),roundtrip.read_bytes())
    def test_unresolved_multilingual_reference_is_real_not_ready(self):
        root=self.root();path,_=self.graph(root,True);r=self.run_cli('token_graph.py',path)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stderr,b'');value=json.loads(r.stdout);self.assertEqual(value['graph_status'],'not_ready');self.assertIn('color.未知',value['problems'][0]['reason'])
    def test_human_initialize_then_json_case_html_and_contrast(self):
        root=self.root();case=root/'カメラ 🧽';r=self.run_cli('initialize_case.py',case,'--title','Camera case','--dominant-journey','Recover a comparison draft','--classification','synthetic')
        self.assertEqual(r.returncode,0,(r.stdout,r.stderr));self.assertIn(b'PASS initialized case',r.stdout);self.assertTrue((case/'experience-case.json').is_file())
        r=self.run_cli('validate_case.py',case/'experience-case.json','--require-artifacts','--json');self.assertEqual(r.returncode,0,(r.stdout,r.stderr));self.assertTrue(r.stdout.isascii());self.assertTrue(json.loads(r.stdout)['valid'])
        r=self.run_cli('inspect_html.py',case/'prototype'/'index.html','--root',case/'prototype','--json');self.assertEqual(r.returncode,0,(r.stdout,r.stderr));self.assertTrue(r.stdout.isascii());self.assertTrue(json.loads(r.stdout)['valid'])
        r=self.run_cli('contrast.py','#000000','#FFFFFF','--minimum','4.5','--json');self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['contrast_ratio'],21)
    def test_json_initialize_and_existing_destination_refusal(self):
        root=self.root();case=root/'カメラ 🧽';args=[case,'--title','カメラ','--dominant-journey','Recover a comparison draft','--classification','synthetic','--json']
        r=self.run_cli('initialize_case.py',*args);self.assertEqual(r.returncode,0,(r.stdout,r.stderr));self.assertTrue(r.stdout.isascii());self.assertTrue(json.loads(r.stdout)['ok']);before=(case/'experience-case.json').read_bytes();self.assertIn('カメラ'.encode(),before)
        r=self.run_cli('initialize_case.py',*args);self.assertEqual(r.returncode,1);value=json.loads(r.stdout);self.assertFalse(value['ok']);self.assertIn(str(case),value['error']);self.assertEqual((case/'experience-case.json').read_bytes(),before)
if __name__=='__main__':unittest.main()