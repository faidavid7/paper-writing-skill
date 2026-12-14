"""從 state.json 產生兩個檔：status.md（agent 面板）與 user/status.md（給使用者的白話進度）。
用法：python scripts/gen_status.py <專案>。兩個檔都不手改。"""
from pathlib import Path
import argparse, collections, json

STAGES = {'0-init': '準備研究', '1-literature': '整理文獻', '2-claim': '確認研究主張', '3-theory': '檢查理論',
          '3D-data': '準備實驗資料', '4-code': '搭程式骨架', '5-experiment': '執行主要實驗',
          '6-ablation': '檢查每個設計有沒有用', '7-convergence': '確認研究證據', '8-structure': '規劃論文架構',
          '9-deck': '整理架構簡報', '10-section': '規劃各章節', '11-writing': '撰寫論文',
          '12-polish': '修順全文', '13-quality': '檢查論文品質', '14-delivery': '整理成果'}
GATES = {'1-claims': '研究方向與主要主張', '2-convergence': '研究證據與結論範圍', '3-structure-deck': '論文架構'}
# 進入左邊的階段前，右邊的關卡要先通過
GATE_BEFORE = [('3-theory', '1-claims'), ('8-structure', '2-convergence'), ('10-section', '3-structure-deck')]
CHECK = {'pending': '尚未確認', 'approved': '已確認', 'returned': '需要修改'}
DATA = {'not_started': '尚未開始', 'preparing': '正在整理', 'qa': '正在核對品質', 'approved': '已通過驗收',
        'blocked': '有問題待解決', 'not_applicable': '這項研究不需要資料集'}
AGENT_STATES = ('waiting', 'running', 'paused', 'done', 'returned', 'accepted', 'blocked', 'failed')


def bullets(items, empty):
    return ['- ' + str(i) for i in items] or [empty]


def user_view(s):
    u = s['user_update']
    return ['# 研究進度', '', f"**目前：** {STAGES[s['stage']]}", f"**資料：** {DATA[s['dataset']['status']]}", '',
            '## 已完成與重要發現', *bullets(u['completed'] + u['findings'], '目前沒有已驗收的研究發現。'), '',
            '## 下一步', u['next'] or '確認下一個研究階段。', '',
            '## 卡住的事', *bullets(u['blockers'], '目前沒有。'), '',
            '## 三個研究決策', *[f"- {n}：{CHECK[s['checkpoints'][k]]}" for k, n in GATES.items()]]


def agent_view(s):
    agents, cv = s['agents'], s['code_version']
    layers = collections.defaultdict(collections.Counter)
    for a in agents:
        layers[a['layer']][a['state']] += 1
    out = [f"# Agent 狀態：{s['paper'] or '（未命名）'}", '',
           f"- 階段：{s['stage']}（{STAGES[s['stage']]}）",
           f"- Agent：共 {len(agents)} 個，工作中 {sum(a['state'] == 'running' for a in agents)} 個",
           f"- 未解衝突：{s['conflicts_open']}",
           f"- Code：{cv['skeleton']} + [{', '.join(cv['plugins'])}]",
           f"- 資料：{s['dataset']['release_id'] or '尚無 release'}（{s['dataset']['status']}）", '',
           '## 每層幾個', '', '| 層 | 總數 | 狀態 |', '|---|---|---|']
    out += [f"| {k} | {sum(c.values())} | {'、'.join(f'{x} {n}' for x, n in c.items())} |" for k, c in sorted(layers.items())]
    out += ['', '## 每個 agent', '', '| ID | 角色 | 誰叫的 | 狀態 | 被叫次數 | 產物 | 更新時間 | 備註 |', '|---|---|---|---|---|---|---|---|']
    out += ['| ' + ' | '.join(str(a.get(k, '')) for k in ('id', 'role', 'called_by', 'state', 'calls', 'output', 'updated', 'note')) + ' |' for a in agents]
    return out


def render(root):
    root = Path(root)
    s = json.loads((root / 'state.json').read_text(encoding='utf-8'))
    (root / 'user').mkdir(exist_ok=True)
    for path, lines in (('user/status.md', user_view(s)), ('status.md', agent_view(s))):
        (root / path).write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('project')
    render(p.parse_args().project)
