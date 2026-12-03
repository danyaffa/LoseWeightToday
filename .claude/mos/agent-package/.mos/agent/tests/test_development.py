"""Real Git approval binding: changed briefs, stale source and expiry stop builds."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import development
from common import Blocked


class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.git('init','-q');self.git('config','user.name','Test');self.git('config','user.email','test@example.invalid')
        (self.root/'.mos').mkdir();(self.root/'src').mkdir();(self.root/'src/page.tsx').write_text('old')
        self.config={'version':1,'development':{'enabled':False,'approved_paths':['src/'],'max_files':8}}
        (self.root/'.mos/config.json').write_text(json.dumps(self.config));self.commit()
        self.data={'schema':'mos-project-brief','version':1,'status':'APPROVED_FOR_HANDOFF',
                   'requirements':{'repository':'owner/app'},'plan':'Add an approved accessible public page'}
        (self.root/'.mos/approved-brief.json').write_text(json.dumps(self.data))
    def tearDown(self):self.temp.cleanup()
    def git(self,*args):return subprocess.check_output(['git','-C',str(self.root),*args],stderr=subprocess.STDOUT).decode()
    def commit(self):self.git('add','.');self.git('commit','-qm','test')
    def approved(self):development.approve(self.config,self.root,'Developer');self.commit()
    def configured(self):
        with patch.object(development,'host_repo',return_value='owner/app'):
            return development.configure(self.config,self.root)
    def test_explicit_approval_maps_only_approved_scope(self):
        self.approved();cfg=self.configured();self.assertTrue(cfg['_development']);self.assertEqual(cfg['repair']['approved_paths'],['src/'])
        self.assertFalse('repair' in self.config)
    def test_changed_brief_invalidates_approval(self):
        self.approved();self.data['plan']='different';(self.root/'.mos/approved-brief.json').write_text(json.dumps(self.data))
        with self.assertRaises(Blocked):self.configured()
    def test_changed_source_requires_reapproval(self):
        self.approved();(self.root/'src/page.tsx').write_text('other work');self.commit()
        with self.assertRaises(Blocked):self.configured()
    def test_uncommitted_source_refused(self):
        self.approved();(self.root/'src/page.tsx').write_text('other work')
        with self.assertRaises(Blocked):self.configured()
    def test_expired_and_cross_repository_approval_refused(self):
        self.approved();self.config['development']['expires_at']=1
        with self.assertRaises(Blocked):self.configured()
        self.config['development']['expires_at']=9999999999;self.config['development']['repository']='other/app'
        with self.assertRaises(Blocked):self.configured()
    def test_protected_paths_refused_before_approval(self):
        self.config['development']['approved_paths']=['.github/']
        with self.assertRaises(Blocked):development.approve(self.config,self.root,'Developer')
        self.config['development']['approved_paths']=['../other']
        with self.assertRaises(Blocked):development.approve(self.config,self.root,'Developer')
    def test_no_approval_or_draft_cannot_build(self):
        with self.assertRaises(Blocked):self.configured()
        self.data['status']='DRAFT';(self.root/'.mos/approved-brief.json').write_text(json.dumps(self.data))
        with self.assertRaises(Blocked):development.approve(self.config,self.root,'Developer')


if __name__=='__main__':unittest.main()

class BuildRunnerTests(unittest.TestCase):
    """Simulated provider calls verify runner wiring, not live model execution."""
    def run_task(self, gate_state):
        import repair
        import contextlib
        cfg={'repair':{'enabled':True,'approved_paths':['src/'],'instructions':'Approved page','max_files':8},
             'preview_isolation':{'required':False},'deployment':{'timeout_seconds':1},'_development':True}
        calls=[];results=[]
        class GH:
            def __init__(self,*args):pass
            def branch_exists(self,branch):return False
            def call(self,method,path,body=None):
                calls.append((method,path,body))
                return {'default_branch':'main'} if path=='' else {'html_url':'https://github.com/owner/app/pull/1'}
        def command(argv,**kw):
            if argv[:3]==['git','rev-parse','HEAD']:return 'a'*40
            return ''
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(repair,'load_config',return_value={}))
            stack.enter_context(patch.object(development,'configure',return_value=cfg))
            stack.enter_context(patch.object(repair,'host_repo',return_value='owner/app'))
            stack.enter_context(patch.object(repair,'GitHub',GH))
            stack.enter_context(patch.object(repair,'run',side_effect=command))
            stack.enter_context(patch.object(repair,'changed_paths',return_value=['src/page.tsx']))
            stack.enter_context(patch.object(repair,'run_checks',return_value={'passed':True,'results':[{'check':'simulated','result':'PASS'}]}))
            stack.enter_context(patch.object(repair,'exact_commit_gate',return_value={'state':gate_state}))
            stack.enter_context(patch.object(repair,'write_result',side_effect=lambda name,data:results.append((name,data))))
            stack.enter_context(patch.dict('os.environ',{'ANTHROPIC_API_KEY':'unit-test-placeholder','GITHUB_TOKEN':'unit-test-placeholder'}))
            code=repair.main('build')
        return code,calls,results
    def test_green_creates_only_draft_build_pr(self):
        code,calls,results=self.run_task('GREEN')
        self.assertEqual(code,0)
        pr=[body for method,path,body in calls if method=='POST' and path=='/pulls'][0]
        self.assertTrue(pr['draft']);self.assertEqual(pr['title'],'MOS agent: approved build')
        self.assertEqual(results[-1][0],'build');self.assertEqual(results[-1][1]['status'],'PR_CREATED')
    def test_red_stops_without_opening_pr(self):
        code,calls,results=self.run_task('RED')
        self.assertEqual(code,1);self.assertFalse(any(path=='/pulls' for _,path,_ in calls))
        self.assertEqual(results[-1][1]['status'],'STOPPED_DEPLOYMENT_RED')
