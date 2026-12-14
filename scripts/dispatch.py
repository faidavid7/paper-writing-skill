"""把派工單組成完整的 prompt。缺必要資料就報錯，不讓 agent 在資料不足時開工。

用法：python scripts/dispatch.py <專案> handoff/tasks/<task_id>.json
"""
from pathlib import Path
import argparse, json, re, sys
SKILL = Path(__file__).resolve().parents[1]
REQUIRED = ['task_id', 'agent_id', 'role', 'goal', 'write_paths', 'acceptance', 'report_to']

def find(project, pattern):
    """回傳符合的檔案；空檔不算。"""
    hits = project.glob(pattern) if '*' in pattern else [project / pattern]
    out = []
    for p in sorted(hits):
        if p.is_dir(): out += [q for q in sorted(p.rglob('*')) if q.is_file() and q.stat().st_size]
        elif p.is_file() and p.stat().st_size: out.append(p)
    return out

def build(project, task):
    project = Path(project).resolve()
    roles = json.loads((SKILL / 'common/role-index.json').read_text(encoding='utf-8'))
    problems = [f'派工單缺 {k}' for k in REQUIRED if not task.get(k)]
    role = roles.get(task.get('role'))
    if not role: raise ValueError(f"沒有這個角色：{task.get('role')}")
    cold = role.get('cold', False)
    if not cold and not task.get('context'): problems.append('派工單缺 context（上游結論、為什麼現在做這件事）')
    if cold and (task.get('context') or task.get('tried')): problems.append('這個角色要獨立判斷，context 與 tried 要留空')
    reviewed = roles.get(task.get('review_role'))
    if task['role'] == 'low-critic' and not reviewed: problems.append('低層 critic 要填 review_role（被審的是哪個角色），它才看得到那個角色的完成條件')
    if task['role'] in ('low-critic', 'code-review') and not task.get('inputs'): problems.append('inputs 要列出被審的檔案')
    files = []
    for item in role['inputs'] + task.get('inputs', []):
        optional, pattern = item.startswith('?'), item.lstrip('?')
        hits = find(project, pattern)
        if not hits and not optional: problems.append(f'缺輸入或檔案是空的：{pattern}')
        if len(hits) > 12: files.append(f'{project / pattern}（共 {len(hits)} 個檔，先看檔名再挑）')
        else: files += [str(p) for p in hits]
    brief = project / 'brief.md'
    text = brief.read_text(encoding='utf-8') if brief.is_file() else ''
    if not cold and not re.search(r'^- 主題：[ \t]*\S', text, re.M): problems.append('brief.md 還沒填主題')
    if not cold and not re.search(r'^- 目標會議與語言：[ \t]*\S', text, re.M): problems.append('brief.md 還沒填目標會議與語言（未定就寫「未定、英文」）')
    if problems: raise ValueError('不能派工：\n- ' + '\n- '.join(problems))
    lines = lambda xs: '\n'.join(f'- {x}' for x in (xs if isinstance(xs, list) else [xs]))
    guide = ['common/agent-rules.md', role['file'], *role['reads']] + ([reviewed['file']] if reviewed else [])
    part = [f"你是：{role['name']}，id {task['agent_id']}", f'專案資料夾：{project}\nSkill 資料夾：{SKILL}（說明檔提到的 `references/`、`scripts/`、`templates/`、`common/` 都在這裡；不要改這個資料夾）',
            '# 開工先讀（方法與規則）\n' + lines([str(SKILL / g) for g in dict.fromkeys(guide)]),
            f"# 目標\n{task['goal']}"]
    if not cold:
        part.append(f"# 為什麼現在做這件事\n{task['context']}")
        part.append(f"# 前面試過什麼\n{task.get('tried') or '沒有紀錄。開工前自己查一次紀錄本。'}")
    part.append('# 輸入（必讀，先讀完再動手）\n' + lines(list(dict.fromkeys(files)) or ['沒有固定輸入，只看這張派工單']))
    if task.get('input_versions'): part.append('# 輸入版本\n' + lines([f'{k}：{v}' for k, v in task['input_versions'].items()]))
    part.append('# 可以寫的路徑\n' + lines(task['write_paths']))
    part.append('# 完成條件（加上角色檔寫的）\n' + lines(task['acceptance']))
    part.append('# 紅線\n照 agent-rules.md 與角色檔。' + ('這次另外：\n' + lines(task['red_lines']) if task.get('red_lines') else ''))
    part.append(f"# 預算\n{task.get('budget') or '沒有特別限制；預估超過 2 小時先回報。'}")
    part.append(f"# 回報\n回報給 {task['report_to']}，最多 10 行，格式在 agent-rules.md §6。細節寫進檔案。\n"
                '資料不夠你做判斷時，先自己到專案資料夾找；找不到就回報缺什麼，不要猜。')
    if not cold: part.append('# 附：整篇論文的摘要\n' + text.strip())
    return '\n\n'.join(part) + '\n'

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('project'); a.add_argument('task'); a = a.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    path = Path(a.project) / a.task
    try: print(build(a.project, json.loads(path.read_text(encoding='utf-8'))))
    except ValueError as e: sys.exit(str(e))
