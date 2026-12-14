import csv,json,re,sys,tempfile,unittest,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from prepare_tabular import prepare,profile,sha
from validate_release import validate
from load_tabular import load
from init_project import initialize
from state_update import update
from gen_status import render
from finalize_release import seal
from dispatch import build
from check_polish import compare
class TestWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.r=Path(self.tmp.name);self.src=self.r/'raw.csv';self.pol=self.r/'policy.json'
        self.p=json.loads((ROOT/'templates/data-policy.json').read_text(encoding='utf-8'));self.p.update(source_name='synthetic',source_version='1',license='synthetic fixture',approved_by_l2='test fixture only',numeric_features=['x'],categorical_features=['kind'],ratios=[.5,.25,.25]);self.make()
    def tearDown(self):self.tmp.cleanup()
    def make(self):
        with self.src.open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['id','x','kind','label','group','time']);w.writerows([[f's{i}', '' if i==2 else i, 'a' if i<12 else 'b', str(i%2), f'g{i//2}',i] for i in range(24)])
    def prep(self,name='rel1'):
        self.pol.write_text(json.dumps(self.p));return prepare(self.src,self.pol,self.r/name)
    def test_profile_and_train_fit(self):
        profile(self.src,self.r/'profile.json');self.assertEqual(json.loads((self.r/'profile.json').read_text(encoding='utf-8'))['raw_rows'],24)
        self.p.update(split_strategy='time',time_column='time');r=self.prep();self.assertEqual(validate(r),[])
        q=json.loads((r/'recipe.json').read_text(encoding='utf-8'))['parameters'];self.assertEqual(q['numeric']['x']['median'],6);self.assertEqual(q['categorical']['kind']['vocab'],['a'])
        with (r/'test.csv').open() as f:self.assertTrue(all(row['kind']=='-1' for row in csv.DictReader(f)))
        self.assertTrue(validate(r,True));self.assertRaises(ValueError,load,r)
    def test_group_split(self):
        self.p.update(split_strategy='group',group_column='group');r=self.prep();self.assertEqual(validate(r),[])
        sp=json.loads((r/'split.json').read_text(encoding='utf-8'));self.assertEqual(sum(map(len,sp['groups'].values())),12)
    def test_random_repeatability(self):
        a=self.prep('a');b=self.prep('b');self.assertEqual(sha(a/'split.json'),sha(b/'split.json'));self.assertEqual(sha(a/'train.csv'),sha(b/'train.csv'))
    def test_stratified(self):
        self.p['split_strategy']='stratified';r=self.prep();self.assertEqual(validate(r),[])
        for split in ['train','validation','test']:
            with (r/f'{split}.csv').open() as f:self.assertEqual({x['label'] for x in csv.DictReader(f)},{'0','1'})
    def test_tamper(self):
        r=self.prep();(r/'train.csv').write_text('tampered');self.assertTrue(validate(r))
    def test_no_overwrite(self):
        r=self.prep();self.assertRaises(ValueError,prepare,self.src,self.pol,r)
    def test_policy_required(self):
        self.p['approved_by_l2']='';self.assertRaises(ValueError,self.prep)
    def test_bad_split_policy(self):
        self.p['group_column']='group';self.assertRaises(ValueError,self.prep)
    def test_quarantine_accounting(self):
        with self.src.open('a') as f:f.write('s24,bad,a,0,g12,24\n')
        self.p['invalid_row_policy']='quarantine';r=self.prep();self.assertEqual(json.loads((r/'manifest.json').read_text(encoding='utf-8'))['counts']['excluded'],1);self.assertEqual(validate(r),[])
    def test_approval_and_loader(self):
        r=self.prep();m=json.loads((r/'manifest.json').read_text(encoding='utf-8'));m['status']='approved'
        for role in ['qa','l2','code_review']:
            f=r/(role+'.md');f.write_text('SYNTHETIC TEST FIXTURE - not real review');m['files'][f.name]=sha(f)
        for role in ['qa','l2','code_review']:m['approvals'][role]={'reviewer':'fixture','decision':'accepted','evidence':role+'.md','files':m['files']}
        (r/'manifest.json').write_text(json.dumps(m));self.assertEqual(validate(r,True),[]);self.assertEqual(len(load(r)['X']),12);self.assertRaises(PermissionError,load,r,'test');self.assertEqual(len(load(r,'test',evaluation=True)['X']),6)
    def test_seal_and_stale_review(self):
        r=self.prep();reviews=self.r/'reviews';reviews.mkdir();files={p.name:sha(p) for p in r.iterdir() if p.name!='manifest.json'}
        for role in ['qa','l2','code_review']:
            (reviews/(role+'.json')).write_text(json.dumps({'release_id':r.name,'reviewer':'synthetic '+role,'decision':'accepted','rationale':'test fixture only','files':files}))
        f=r/'data-card.md';original=f.read_text(encoding='utf-8');f.write_text(original+'changed',encoding='utf-8');self.assertRaises(ValueError,seal,r,reviews);f.write_text(original,encoding='utf-8');seal(r,reviews);self.assertEqual(validate(r,True),[]);self.assertEqual(len(load(r)['X']),12);self.assertRaises(ValueError,seal,r,reviews)
    def reviews(self,r,reviewer=lambda role:role):
        d=self.r/'rv';d.mkdir(exist_ok=True);files={p.relative_to(r).as_posix():sha(p) for p in r.rglob('*') if p.is_file() and p.name!='manifest.json'}
        for role in ['qa','l2','code_review']:(d/(role+'.json')).write_text(json.dumps({'release_id':r.name,'reviewer':reviewer(role),'decision':'accepted','rationale':'測試','files':files},ensure_ascii=False),encoding='utf-8')
        return d
    def test_chinese_columns_and_subfolder(self):
        self.src.write_text('id,x,標籤,病人\n'+''.join(f's{i},{i},{"正常" if i%2 else "異常"},病人{i//2}\n' for i in range(24)),encoding='utf-8')
        self.p.update(source_name='中文資料',label_column='標籤',categorical_features=[],split_strategy='group',group_column='病人');r=self.prep()
        (r/'reports').mkdir();(r/'reports/qa.md').write_text('報告',encoding='utf-8');seal(r,self.reviews(r))
        self.assertEqual(validate(r,True),[]);self.assertIn('reports/qa.md',json.loads((r/'manifest.json').read_text(encoding='utf-8'))['files']);self.assertEqual(set(load(r)['y']),{'正常','異常'})
    def test_reviewers_must_differ(self):
        r=self.prep();self.assertRaises(ValueError,seal,r,self.reviews(r,lambda role:'same'))
    def test_state_and_status(self):
        p=initialize(self.r/'project');ok={'1-claims':'approved','2-convergence':'pending','3-structure-deck':'pending'}
        agent={'id':'th-1','role':'theory','layer':'2-research','called_by':'l2','state':'running','calls':1,'output':'','updated':'','note':''}
        s=update(p,0,{'stage':'3D-data','checkpoints':ok,'dataset':{'status':'preparing','release_id':'','manifest_sha256':''},'agents':[agent]});self.assertEqual(s['revision'],1)
        self.assertRaises(ValueError,update,p,0,{'stage':'4-code'});initialize(p);render(p)
        user=(p/'user/status.md').read_text(encoding='utf-8');self.assertIn('準備實驗資料',user);self.assertNotIn('th-1',user)
        self.assertIn('| 2-research | 1 | running 1 |',(p/'status.md').read_text(encoding='utf-8'))
    def test_gates_and_typos_blocked(self):
        p=initialize(self.r/'project')
        for patch in [{'stage':'3-theory'},{'stage':'literature'},{'checkpoints':{'1-claims':'ok'}},{'agents':[{'id':'x'}]}]:self.assertRaises(ValueError,update,p,0,patch)
        c={'1-claims':'approved','2-convergence':'pending','3-structure-deck':'pending'}
        self.assertRaises(ValueError,update,p,0,{'stage':'5-experiment','checkpoints':c})
        d={'status':'not_applicable','release_id':'','manifest_sha256':''};update(p,0,{'stage':'5-experiment','checkpoints':c,'dataset':d})
        self.assertRaises(ValueError,update,p,1,{'stage':'8-structure'});self.assertRaises(ValueError,update,p,1,{'stage':'10-section'})
    def test_dispatch_needs_enough_context(self):
        p=initialize(self.r/'project');t={'task_id':'t1','agent_id':'th-1','role':'theory','goal':'判斷 P1','context':'C1 需要 P1','write_paths':['2-research/theory/P1.md'],'acceptance':['三種結論之一'],'report_to':'l2'}
        with self.assertRaises(ValueError) as e:build(p,t)
        for w in ['2-research/plan.md','library.jsonl','brief.md']:self.assertIn(w,str(e.exception))
        (p/'2-research/plan.md').write_text('計畫',encoding='utf-8');(p/'0-literature/library.jsonl').write_text('{}',encoding='utf-8')
        b=p/'brief.md';b.write_text(b.read_text(encoding='utf-8').replace('- 主題：','- 主題：測試主題').replace('目標會議與語言：','目標會議與語言：未定、英文'),encoding='utf-8')
        s=build(p,t)
        for w in ['測試主題','C1 需要 P1','theory-methods.md','agent-rules.md','plan.md']:self.assertIn(w,s)
        self.assertRaises(ValueError,build,p,{**t,'context':''})
    def test_dispatch_keeps_reviewers_independent(self):
        p=initialize(self.r/'project');t={'task_id':'t2','agent_id':'lc-1','role':'low-critic','review_role':'theory','goal':'審 P1','inputs':['claims.md'],'write_paths':['critics/low-level/th-1-1.md'],'acceptance':['每條附位置'],'report_to':'th-1'}
        s=build(p,t);self.assertNotIn('整篇論文的摘要',s);self.assertIn('2-research',s)
        self.assertRaises(ValueError,build,p,{**t,'context':'作者覺得很好'});self.assertRaises(ValueError,build,p,{**t,'review_role':''})
    def test_polish_check(self):
        base=r"""We evaluate on 2 datasets \cite{lee2024,wu2023}. Accuracy is 82.1\% over 1,000 images, not 90\%. % note 77
\includegraphics[width=0.48\linewidth]{a.pdf} \begin{equation}\label{eq:l} L = a + b \end{equation} with $\lambda>0$.
\begin{tabular}{lc} Ours & 82.1 \\ Base & 74.2 \\ \end{tabular}"""
        def run(new):
            for n,t in (('b',base),('a',new)):(self.r/n).mkdir(exist_ok=True);(self.r/n/'m.tex').write_text(t,encoding='utf-8')
            return compare(self.r/'b',self.r/'a')
        self.assertEqual(run(base),([],[]))
        ok=base.replace('We evaluate on 2 datasets','On 2 datasets, we evaluate the method').replace('0.48','0.9').replace('L = a + b','L &= a \\\\ &+ b').replace('1,000','1000')
        self.assertEqual(run(ok),([],[]))
        for old,new in [('82.1\\%','83.1\\%'),('a + b','a - b'),(',wu2023',''),('Ours & 82.1 \\\\ Base & 74.2','Ours & 74.2 \\\\ Base & 82.1'),('eq:l','eq:m')]:self.assertTrue(run(base.replace(old,new))[0],old)
        for old,new in [('>0','<0'),('Accuracy is','Accuracy is always'),(', not 90\\%',', below 90\\%')]:self.assertTrue(run(base.replace(old,new))[1],old)
class TestDocs(unittest.TestCase):
    """文件之間的一致性：v2 就是在這裡壞掉的。"""
    docs={p:p.read_text(encoding='utf-8') for p in ROOT.rglob('*.md')}
    def test_registry_matches_files_and_readme(self):
        roles=json.loads((ROOT/'common/role-index.json').read_text(encoding='utf-8'));readme=(ROOT/'README.md').read_text(encoding='utf-8')
        for k,v in roles.items():
            self.assertTrue((ROOT/v['file']).is_file(),k)
            for f in v['reads']:self.assertTrue((ROOT/f).is_file(),(k,f))
            self.assertIn(f"| {v['name']} |",readme);self.assertIn(f"| {v['calls']} | {v['max_parallel']} | `{v['file']}` |",readme)
            for c in v['callers']:self.assertTrue(c in roles or c in ('使用者','任何工作 agent'),(k,c))
    def test_dispatch_hands_over_what_role_file_asks_for(self):
        for k,v in json.loads((ROOT/'common/role-index.json').read_text(encoding='utf-8')).items():
            given={'common/agent-rules.md',v['file'],*v['reads']}
            for line in (ROOT/v['file']).read_text(encoding='utf-8').splitlines():
                if line.startswith('開工先讀'):
                    for f in re.findall(r'`([\w./-]+\.md)`',line.split('。')[0]):self.assertIn(f,given,k)  # 第一句才是必讀，後面是有條件才讀
    def test_stages_match_skill(self):
        from gen_status import STAGES
        self.assertEqual(re.findall(r'^\| `(\d+D?-\w+)` \|',(ROOT/'SKILL.md').read_text(encoding='utf-8'),re.M),list(STAGES))
    def test_tables_have_matching_columns(self):
        for p,s in self.docs.items():
            lines=s.splitlines()
            for i,l in enumerate(lines):
                if i and re.fullmatch(r'\s*\|(\s*:?-+:?\s*\|)+\s*',l):self.assertEqual(l.count('|'),lines[i-1].count('|'),f'{p.name}:{i+1}')
    def test_referenced_skill_files_exist(self):
        for p,s in self.docs.items():
            if p.name in ('CHANGELOG.md','MIGRATION.md'):continue
            for ref in re.findall(r'`((?:references|protocols|templates|scripts|common|critics|data/references|data/agents)/[\w./-]+\.\w+)`',s):self.assertTrue((ROOT/ref).is_file(),f'{p.relative_to(ROOT)} -> {ref}')
if __name__=='__main__':unittest.main()
