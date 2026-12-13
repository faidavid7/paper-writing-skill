"""Seal a draft only after supplied real human/agent review records. No automatic approvals."""
import argparse,hashlib,json,os,tempfile
from pathlib import Path
from validate_release import validate

def seal(root,review_dir):
    root=Path(root).resolve();review_dir=Path(review_dir).resolve();mp=root/'manifest.json';m=json.loads(mp.read_text(encoding='utf-8'))
    if m['status']!='draft':raise ValueError('Only an unapproved draft can be sealed')
    # Lead may enrich documentation before review. Capture complete current file hashes.
    files={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and p!=mp}
    if any(p.is_symlink() for p in root.rglob('*')):raise ValueError('Symlinks not supported by this helper')
    records={}
    for role in ['qa','l2','code_review']:
        f=review_dir/f'{role}.json';record=json.loads(f.read_text(encoding='utf-8'))
        if record.get('release_id')!=root.name or record.get('decision')!='accepted' or not record.get('reviewer') or not record.get('rationale') or record.get('files')!=files:raise ValueError(f'{role}: missing, stale or non-accepted review record')
        records[role]=record
    if len({r['reviewer'] for r in records.values()})!=3:raise ValueError('qa, l2 and code_review need three different reviewers')
    # Validation of enriched draft without modifying existing files on failure.
    original=mp.read_bytes();created=[];m['files']=files
    try:
        mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        errors=validate(root)
        if errors:raise ValueError('; '.join(errors))
        for role,r in records.items():
            f=root/f'review-{role}.json'
            if f.exists():raise ValueError('Review record path already exists')
            f.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');created.append(f);files[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
        m['status']='approved';m['files']=files
        m['approvals']={role:{'reviewer':record['reviewer'],'decision':'accepted','evidence':f'review-{role}.json','files':files} for role,record in records.items()}
        mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        errors=validate(root,True)
        if errors:raise ValueError('; '.join(errors))
    except BaseException:
        mp.write_bytes(original)
        for f in created:f.unlink(missing_ok=True)
        raise
    return hashlib.sha256(mp.read_bytes()).hexdigest()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('release');p.add_argument('review_dir');a=p.parse_args();print(seal(a.release,a.review_dir))
