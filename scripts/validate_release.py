"""Structural and integrity validation, not a scientific approval or access-control check."""
import argparse,csv,hashlib,json,re
from pathlib import Path
from itertools import combinations

def validate(root,require_approved=False):
    root=Path(root).resolve();m=json.loads((root/'manifest.json').read_text(encoding='utf-8'));errors=[]
    def check(test,msg):
        if not test:errors.append(msg)
    check(m.get('release_id')==root.name,'release ID mismatch')
    check(m.get('status') in ('draft','approved'),'invalid release status')
    check(m.get('fit_scope')=='train','fit scope must be train')
    for k in ['name','version','license','sha256']:check(bool(m.get('source',{}).get(k)),f'missing source {k}')
    files=m.get('files',{});required={'schema.json','split.json','recipe.json','agent-brief.md','data-card.md','quality-report.md'}
    check(required<=set(files),'missing required tracked files')
    for name,digest in files.items():
        p=(root/name).resolve()
        if root not in p.parents or not p.is_file():errors.append(f'invalid file: {name}');continue
        check(hashlib.sha256(p.read_bytes()).hexdigest()==digest,f'hash mismatch: {name}')
    try:
        sp=json.loads((root/'split.json').read_text(encoding='utf-8'));recipe=json.loads((root/'recipe.json').read_text(encoding='utf-8'));keys=['train','validation','test'];ids=sp['ids'];counts=m['counts']
        check(sp['strategy']==m['split_strategy'],'split strategy mismatch')
        check(counts['raw']==counts['excluded']+sum(counts[k] for k in keys),'row accounting mismatch')
        for k in keys:
            check(len(ids[k])==len(set(ids[k]))==counts[k] and counts[k]>0,f'{k} count/duplicate ID mismatch')
        for x,y in combinations(keys,2):check(not(set(ids[x])&set(ids[y])),f'ID overlap {x}/{y}')
        if sp['strategy']=='group':
            groups=sp['groups']
            for k in keys:check(bool(groups[k]),f'missing group evidence: {k}')
            for x,y in combinations(keys,2):check(not(set(groups[x])&set(groups[y])),f'group overlap {x}/{y}')
        if sp['strategy']=='time':
            t=sp['time_ranges'];check(t['train'][0]<=t['train'][1]<t['validation'][0]<=t['validation'][1]<t['test'][0]<=t['test'][1],'time overlap/order')
        check(recipe.get('parameters',{}).get('fit_scope')=='train','recipe fit scope mismatch')
        check(recipe.get('source_sha256')==m['source']['sha256'],'recipe source hash mismatch')
        if all(f'{k}.csv' in files for k in keys):
            schema=json.loads((root/'schema.json').read_text(encoding='utf-8'));id_col=schema['id'];expected=[id_col]+schema['numeric']+schema['categorical_encoded']+[schema['label']]
            for k in keys:
                with (root/f'{k}.csv').open(newline='',encoding='utf-8') as f:
                    rd=csv.DictReader(f);check(rd.fieldnames==expected,f'CSV schema mismatch: {k}');check([r[id_col] for r in rd]==ids[k],f'CSV ID order mismatch: {k}')
    except (KeyError,ValueError,TypeError,OSError) as e:errors.append(f'invalid split/recipe/CSV: {e}')
    if require_approved or m.get('status')=='approved':
        check(m.get('status')=='approved','release not approved')
        for role in ['qa','l2','code_review']:
            a=m.get('approvals',{}).get(role)
            check(isinstance(a,dict) and bool(a.get('reviewer')) and a.get('decision')=='accepted' and bool(a.get('evidence')) and a.get('files')==files,f'missing or stale {role} approval')
            if isinstance(a,dict) and a.get('evidence'):
                ev=(root/str(a['evidence'])).resolve();check(root in ev.parents and ev.is_file() and a['evidence'] in files,f'untracked {role} evidence')
                if ev.suffix=='.json' and root in ev.parents and ev.is_file():
                    try:
                        rec=json.loads(ev.read_text(encoding='utf-8'));payload={k:v for k,v in files.items() if k not in {f'review-{x}.json' for x in ['qa','l2','code_review']}}
                        check(rec.get('release_id')==root.name and rec.get('decision')=='accepted' and rec.get('reviewer')==a.get('reviewer') and rec.get('files')==payload and bool(rec.get('rationale')),f'{role} review does not bind current payload')
                    except (ValueError,OSError):errors.append(f'invalid {role} review record')
    return errors
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('release');p.add_argument('--require-approved',action='store_true');a=p.parse_args();e=validate(a.release,a.require_approved);print('\n'.join(e) if e else 'Structural validation passed; scientific QA remains separate.');raise SystemExit(bool(e))
