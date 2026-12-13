"""Small CSV loader for accepted releases; test access requires explicit evaluation flag.
This is a convention, not a sandbox. Restrict test files using runtime permissions when possible.
"""
import csv,json,argparse
from pathlib import Path
from validate_release import validate

def load(root,split='train',*,evaluation=False):
    root=Path(root)
    if split not in ('train','validation','test'):raise ValueError('Unknown split')
    if split=='test' and not evaluation:raise PermissionError('Test is reserved for the authorized evaluation workflow')
    errors=validate(root,True)
    if errors:raise ValueError('; '.join(errors))
    s=json.loads((root/'schema.json').read_text(encoding='utf-8'));features=s['numeric']+s['categorical_encoded']
    with (root/f'{split}.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    return {'ids':[r[s['id']] for r in rows],'X':[[float(r[c]) if c in s['numeric'] else int(r[c]) for c in features] for r in rows],'y':[r[s['label']] for r in rows],'features':features}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('release');p.add_argument('--split',default='train');p.add_argument('--evaluation',action='store_true');a=p.parse_args();d=load(a.release,a.split,evaluation=a.evaluation);print(json.dumps({'rows':len(d['X']),'features':d['features']},ensure_ascii=False))
