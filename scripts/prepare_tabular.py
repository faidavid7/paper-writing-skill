"""Deterministic local CSV profile/prepare helper. Explicit L2 policy; no auto feature choice.
No automatic scientific approval; test rows are output for the controlled evaluation service.
"""
import argparse,csv,hashlib,json,math,random,statistics,collections,datetime,shutil,tempfile
from pathlib import Path

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj): Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def read_rows(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f);cols=rd.fieldnames or []
        if not cols or len(cols)!=len(set(cols)) or any(not c for c in cols): raise ValueError('Missing or duplicate column names')
        rows=list(rd)
    if any(None in r or None in r.values() for r in rows): raise ValueError('Malformed CSV row width')
    if not rows: raise ValueError('Empty CSV')
    return cols,rows

def profile(p,out):
    cols,rows=read_rows(p)
    dump(out,{'source_sha256':sha(p),'raw_rows':len(rows),'columns':cols,'blank_counts':{c:sum(not r[c].strip() for r in rows) for c in cols},'exact_duplicate_rows':len(rows)-len(set(tuple(r[c] for c in cols) for r in rows)),'scope':'Structural scan only; no learned statistics or target analysis before split.'})

def numeric(v):
    x=float(v)
    if not math.isfinite(x): raise ValueError('Nonfinite numeric value')
    return x

def parse_time(v):
    try:
        x=float(v)
        if math.isfinite(x): return x
    except ValueError: pass
    d=datetime.datetime.fromisoformat(v.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('ISO timestamp must include timezone')
    return d.timestamp()

def split_rows(rows,p):
    ratios=p['ratios'];rng=random.Random(p['seed']);strategy=p['split_strategy'];n=len(rows)
    if len(ratios)!=3 or any(x<=0 for x in ratios) or abs(sum(ratios)-1)>1e-8: raise ValueError('ratios must be three positive values summing to 1')
    def cut(seq):
        n=len(seq);a=int(n*ratios[0]);b=int(n*(ratios[0]+ratios[1]));return [seq[:a],seq[a:b],seq[b:]]
    if strategy=='random':
        seq=rows[:];rng.shuffle(seq);parts=cut(seq)
    elif strategy=='group':
        grouped=collections.defaultdict(list)
        for r in rows: grouped[r[p['group_column']]].append(r)
        keys=sorted(grouped);rng.shuffle(keys);parts=[[r for k in ks for r in grouped[k]] for ks in cut(keys)]
    elif strategy=='time':
        grouped=collections.defaultdict(list)
        for r in rows: grouped[parse_time(r[p['time_column']])].append(r)
        parts=[[r for k in ks for r in grouped[k]] for ks in cut(sorted(grouped))]
    elif strategy=='stratified':
        grouped=collections.defaultdict(list)
        for r in rows: grouped[r[p['label_column']]].append(r)
        parts=[[],[],[]]
        for label in sorted(grouped):
            seq=grouped[label];rng.shuffle(seq);sub=cut(seq)
            if any(not x for x in sub): raise ValueError('Too few rows per label for requested stratification')
            for dest,ss in zip(parts,sub):dest.extend(ss)
        for part in parts:rng.shuffle(part)
    else: raise ValueError('Unsupported split; use approved custom adapter for official or complex split')
    if any(not x for x in parts):raise ValueError('Empty split: more samples/groups or different approved ratios needed')
    return dict(zip(['train','validation','test'],parts))

def prepare(src,policy,out):
    src=Path(src);policy=Path(policy);out=Path(out)
    if out.exists():raise ValueError('Release exists; use a new release ID')
    p=json.loads(policy.read_text(encoding='utf-8'));cols,rows=read_rows(src)
    if not all(p.get(k) for k in ['source_name','source_version','license','sample_unit','approved_by_l2','id_column','label_column']):raise ValueError('Source, version, license, sample unit, ID/label and L2 policy approval required')
    ids=p['id_column'];label=p['label_column'];nums=p['numeric_features'];cats=p['categorical_features'];features=nums+cats;group=p.get('group_column');tm=p.get('time_column');strategy=p['split_strategy'];missing=set(p['missing_tokens'])
    if not features or len(features)!=len(set(features)) or set(features)&set(x for x in [ids,label,group,tm] if x):raise ValueError('Features must be unique and exclude ID, label, group and time')
    required=[ids,label]+features+[x for x in [group,tm] if x]
    if len(required)!=len(set(required)) or not set(required)<=set(cols):raise ValueError('Invalid or missing columns')
    if group and strategy!='group':raise ValueError('Group column requires group split in this helper; use custom adapter for combined constraints')
    if tm and strategy!='time':raise ValueError('Time column requires time split in this helper; use custom adapter for combined constraints')
    if strategy=='group' and not group or strategy=='time' and not tm:raise ValueError('Split column required')
    if p['invalid_row_policy'] not in ['error','quarantine'] or p['duplicate_policy'] not in ['error','quarantine_exact'] or p['numeric_missing'] not in ['error','median'] or p['categorical_missing'] not in ['error','mode']:raise ValueError('Unsupported cleaning policy')
    excluded=[];valid=[];seen_ids=set();fingerprints=set();raw_sha=sha(src)
    for ix,raw in enumerate(rows,2):
        r={c:raw[c].strip() for c in required};key=r[ids]
        if key in missing or key in seen_ids:raise ValueError('Missing or repeated sample ID; resolve identity with custom policy')
        seen_ids.add(key)
        reason=None
        if any(r[c] in missing for c in [label]+[x for x in [group,tm] if x]):reason='missing label/group/time'
        try:
            if not reason:
                for c in nums:
                    if r[c] not in missing:r[c]=numeric(r[c])
                    else:r[c]=None
                for c in cats:
                    if r[c] in missing:r[c]=None
                if tm:parse_time(r[tm])
        except (ValueError,OverflowError):reason='invalid numeric/time value'
        if reason:
            if p['invalid_row_policy']=='error':raise ValueError(f'Invalid row {ix}: {reason}')
            excluded.append({'row_number':ix,'reason':reason});continue
        # Exclude ID from duplicate signature; exact feature/label/group/time match only.
        fp=tuple(r[c] for c in required if c!=ids)
        if fp in fingerprints:
            if p['duplicate_policy']=='error':raise ValueError(f'Potential duplicate row {ix}; confirm whether repeated observations are valid')
            excluded.append({'row_number':ix,'reason':'exact selected-field duplicate'});continue
        fingerprints.add(fp);valid.append(r)
    parts=split_rows(valid,p);train=parts['train'];params={'numeric':{},'categorical':{},'fit_scope':'train'}
    for c in nums:
        vals=[r[c] for r in train if r[c] is not None]
        if not vals:raise ValueError(f'No train numeric values for {c}')
        if p['numeric_missing']=='error' and any(r[c] is None for r in valid):raise ValueError(f'Missing numeric {c}')
        med=statistics.median(vals);filled=[r[c] if r[c] is not None else med for r in train];mean=statistics.mean(filled);sd=statistics.pstdev(filled) or 1.0
        params['numeric'][c]={'median':med,'mean':mean,'scale':sd,'standardize':p['standardize']}
    for c in cats:
        vals=[r[c] for r in train if r[c] is not None]
        if not vals:raise ValueError(f'No train categorical values for {c}')
        if p['categorical_missing']=='error' and any(r[c] is None for r in valid):raise ValueError(f'Missing categorical {c}')
        cnt=collections.Counter(vals);mode=sorted(cnt,key=lambda x:(-cnt[x],x))[0];vocab=sorted(cnt)
        params['categorical'][c]={'mode':mode,'vocab':vocab,'unknown_code':-1}
    out.parent.mkdir(parents=True,exist_ok=True);tmp=Path(tempfile.mkdtemp(prefix='.draft-',dir=out.parent))
    try:
        splits={};groups={};times={}
        for name,part in parts.items():
            splits[name]=[r[ids] for r in part]
            if group:groups[name]=sorted({r[group] for r in part})
            if tm:times[name]=[min(parse_time(r[tm]) for r in part),max(parse_time(r[tm]) for r in part)]
            with (tmp/f'{name}.csv').open('w',encoding='utf-8',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=[ids]+features+[label]);writer.writeheader()
                for r in part:
                    result={ids:r[ids],label:r[label]}
                    for c,q in params['numeric'].items():
                        v=q['median'] if r[c] is None else r[c];result[c]=(v-q['mean'])/q['scale'] if q['standardize'] else v
                    for c,q in params['categorical'].items():
                        v=q['mode'] if r[c] is None else r[c];result[c]=q['vocab'].index(v) if v in q['vocab'] else -1
                    writer.writerow(result)
        dump(tmp/'split.json',{'strategy':strategy,'ids':splits,'groups':groups,'time_ranges':times,'seed':p['seed']})
        dump(tmp/'recipe.json',{'policy':p,'parameters':params,'script_sha256':sha(__file__),'source_sha256':raw_sha})
        dump(tmp/'schema.json',{'id':ids,'label':label,'numeric':nums,'categorical_encoded':cats,'unknown_category_code':-1,'note':'Label remains original string; choose model-specific encoding in approved adapter.'})
        dump(tmp/'excluded.json',excluded)
        counts={'raw':len(rows),'excluded':len(excluded),**{n:len(v) for n,v in parts.items()}}
        stats={'train_rows':len(train),'numeric':{c:{'missing':sum(r[c] is None for r in train),'median':params['numeric'][c]['median'],'mean_after_impute':params['numeric'][c]['mean'],'scale':params['numeric'][c]['scale']} for c in nums},'categorical':{c:{'missing':sum(r[c] is None for r in train),'distinct':len(params['categorical'][c]['vocab'])} for c in cats},'label_counts':dict(collections.Counter(r[label] for r in train))}
        dump(tmp/'train-eda.json',stats)
        (tmp/'train-eda.md').write_text('# Training data profile\n'+ '\n'.join(f'- {c}: {v}' for c,v in stats['numeric'].items())+'\n完整統計見 train-eda.json。由 EDA Agent 補圖及解讀。\n',encoding='utf-8')
        (tmp/'agent-brief.md').write_text(f'# Dataset draft — {out.name}\n資料來源：{p["source_name"]} / {p["source_version"]}；樣本：{p["sample_unit"]}。\n訓練 {counts["train"]}、驗證 {counts["validation"]}、測試 {counts["test"]}。\n輸入欄位：{", ".join(features)}；目標：{label}。\n使用 CSV 與 schema.json；類別已編碼，未知類別為 -1。禁止自行重新切分或清洗。\n此版本仍是 draft；QA、Code Review 與 L2 批准後才可正式研究。\n',encoding='utf-8')
        (tmp/'data-card.md').write_text(f'# 資料卡草稿\n來源：{p["source_name"]}；版本：{p["source_version"]}；授權：{p["license"]}。\n原始 {counts["raw"]}，排除 {counts["excluded"]}；train {counts["train"]}、validation {counts["validation"]}、test {counts["test"]}。\n切分：{strategy}；缺失填補與數值轉換只從訓練資料估計。\n待 Dataset Lead 補：採集方式、單位、偏差、授權核查、資料限制及 QA 證據。\n',encoding='utf-8')
        (tmp/'quality-report.md').write_text('# 品質檢查（待獨立 QA）\n已執行 CSV 結構、樣本 ID、明確清洗政策、切分、train-fit 及數量對帳。\n尚未驗證近似重複、語義洩漏、代表性、官方 protocol、權限及 loader smoke test。\n',encoding='utf-8')
        (tmp/'user-dataset-draft.md').write_text(f'# 資料目前的狀況\n這份資料有 {counts["raw"]} 筆原始紀錄。依已指定規則排除 {counts["excluded"]} 筆，剩下 {len(valid)} 筆。\n其中 {counts["train"]} 筆用於訓練，{counts["validation"]} 筆用於選擇方法，{counts["test"]} 筆保留作正式測試。\n填補缺失與轉換數值時，只參考訓練資料。\n目前尚待獨立資料品質檢查；資料偏差與排除影響仍需確認。\n',encoding='utf-8')
        files={f.name:sha(f) for f in sorted(tmp.iterdir()) if f.is_file()}
        dump(tmp/'manifest.json',{'release_id':out.name,'status':'draft','source':{'name':p['source_name'],'version':p['source_version'],'license':p['license'],'sha256':raw_sha},'sample_unit':p['sample_unit'],'split_strategy':strategy,'fit_scope':'train','counts':counts,'files':files,'approvals':{'qa':None,'l2':None,'code_review':None},'limitations':p.get('limitations',[])+['Generic tabular helper; independent semantic leakage/near-duplicate/representation/loader review required.']})
        tmp.rename(out)
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True);raise
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser();s=ap.add_subparsers(dest='cmd',required=True);p=s.add_parser('profile');p.add_argument('csv');p.add_argument('out_json');p=s.add_parser('prepare');p.add_argument('csv');p.add_argument('policy');p.add_argument('release');a=ap.parse_args()
    if a.cmd=='profile':profile(a.csv,a.out_json)
    else:print(prepare(a.csv,a.policy,a.release))
