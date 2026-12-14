"""Initialize a separate research project without overwriting files."""
from pathlib import Path
import argparse, shutil
SKILL = Path(__file__).resolve().parents[1]
def initialize(root):
    root=Path(root).resolve()
    if root==SKILL or SKILL in root.parents: raise ValueError('Project must be outside installed skill')
    for d in ['handoff/tasks','handoff/events','handoff/passports','critics/high-level','critics/low-level','paper','code/skeleton','code/plugins','data/raw','data/releases','data/work','user','2-research/summaries','2-research/theory','2-research/experiments-A','2-research/ablation-B','3-structure/figures','0-literature/readers','5-sentence/polish']:
        (root/d).mkdir(parents=True,exist_ok=True)
    for name in ['state.json','claims.md','0-literature/library.jsonl','0-literature/novelty.md','1-paper/problem-claim.md','1-paper/positioning.md','2-research/lab-notebook.md','3-structure/outline.md','4-section/intro.md','4-section/method.md','4-section/experiments.md']:
        dest=root/name; dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists(): shutil.copyfile(SKILL/name,dest)
    for src,dest in [('research-matrix.md','2-research/research-matrix.md'),('brief.md','brief.md')]:
        if not (root/dest).exists(): shutil.copyfile(SKILL/'templates'/src,root/dest)
    for name,title in [('summary','研究成果摘要'),('dataset','資料說明')]:
        p=root/'user'/f'{name}.md'
        if not p.exists(): p.write_text(f'# {title}\n尚未有經驗證的研究結果。\n',encoding='utf-8')
    return root
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project');a=p.parse_args(); print(initialize(a.project))
