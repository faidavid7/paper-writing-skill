"""Cooperative single-writer CAS with atomic replacement; not an access-control sandbox."""
import argparse, json, os, tempfile, time
from pathlib import Path
from gen_status import AGENT_STATES, CHECK, DATA, GATE_BEFORE, GATES, STAGES

def check(state):
    """擋下拼錯的值與跳過關卡。"""
    order=list(STAGES)
    if state['stage'] not in STAGES: raise ValueError(f"Unknown stage {state['stage']!r}; use one of {order}")
    if set(state['checkpoints'])!=set(GATES) or not set(state['checkpoints'].values())<=set(CHECK): raise ValueError(f'checkpoints need keys {list(GATES)} and values {list(CHECK)}')
    if state['dataset'].get('status') not in DATA: raise ValueError(f'dataset.status must be one of {list(DATA)}')
    for first,gate in GATE_BEFORE:
        if order.index(state['stage'])>=order.index(first) and state['checkpoints'][gate]!='approved': raise ValueError(f"Gate {gate} must be approved before stage {state['stage']}")
    if order.index(state['stage'])>=order.index('5-experiment') and state['dataset']['status'] not in ('approved','not_applicable'): raise ValueError('Dataset release must be approved (or not_applicable) before experiments')
    for a in state['agents']:
        if not {'id','role','layer','called_by','state','calls'}<=set(a) or a['state'] not in AGENT_STATES: raise ValueError(f'Bad agent entry: {a}')

def update(root, expected, patch):
    root=Path(root); path=root/'state.json'; lock=root/'.state.lock'
    deadline=time.monotonic()+5
    while True:
        try: fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY);break
        except FileExistsError:
            if time.monotonic()>deadline: raise RuntimeError('State locked; inspect owner before recovery')
            time.sleep(.05)
    tmp=None
    try:
        os.write(fd,str(os.getpid()).encode());os.close(fd)
        state=json.loads(path.read_text(encoding='utf-8'))
        if state.get('schema_version')!=2: raise ValueError('Migrate old state first')
        if state['revision']!=expected: raise ValueError('Revision conflict: reload and reconcile')
        if 'revision' in patch or 'schema_version' in patch: raise ValueError('Protected state keys')
        if set(patch)-set(state): raise ValueError('Unknown state keys')
        state.update(patch);check(state);state['revision']+=1
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,delete=False) as f:
            tmp=f.name;json.dump(state,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path);tmp=None
        return state
    finally:
        if tmp: Path(tmp).unlink(missing_ok=True)
        lock.unlink(missing_ok=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project');p.add_argument('revision',type=int);p.add_argument('patch_json');a=p.parse_args(); print(json.dumps(update(a.project,a.revision,json.loads(Path(a.patch_json).read_text(encoding='utf-8'))),ensure_ascii=False))
