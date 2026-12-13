"""論文數據圖的共用樣式。整篇論文只用這一份，圖才會一致。需要 matplotlib。

用法：
    from paper_style import use, color, save, COLUMN, FULL
    use()
    fig, ax = plt.subplots(figsize=(COLUMN, 2.2))
    ax.errorbar(x, y, yerr=e, label='Ours', **color('ours'))
    save(fig, '2-research/experiments-A/expA-2/fig_accuracy')
"""
from pathlib import Path
import matplotlib.pyplot as plt

COLUMN, FULL = 3.25, 6.75  # 吋；雙欄會議的單欄與全寬。單欄會議（NeurIPS、ICLR）兩者都改成 5.5

# 本方法用飽和的藍；其他方法用較淡的色盲友善色，再加不同線型與標記，印灰階也分得出來
_OTHERS = [('#D55E00', '--', 's'), ('#009E73', '-.', '^'), ('#CC79A7', ':', 'D'), ('#7F7F7F', (0, (5, 1)), 'v')]

def use():
    plt.rcParams.update({
        'font.family': 'serif', 'font.serif': ['Times New Roman', 'DejaVu Serif'], 'mathtext.fontset': 'stix',
        'font.size': 8, 'axes.labelsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7,
        'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .6, 'legend.frameon': False,
        'lines.linewidth': 1.3, 'lines.markersize': 3.5, 'errorbar.capsize': 2,
        'pdf.fonttype': 42, 'ps.fonttype': 42,  # 投稿系統常拒收 Type 3 字型
        'figure.constrained_layout.use': True})

def color(who):
    """who='ours' 或 0–3（第幾個 baseline）。同一個方法在每張圖用同一個值。"""
    if who == 'ours': return dict(color='#0072B2', linestyle='-', marker='o', zorder=5)
    if not 0 <= who < len(_OTHERS): raise ValueError('一張圖超過 5 條線就看不清楚：拆圖，或把次要的放附錄')
    c, l, m = _OTHERS[who]; return dict(color=c, linestyle=l, marker=m, zorder=3)

def save(fig, path):
    """存 PDF（放論文）與 PNG（給 agent 自己打開檢查）。"""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix('.pdf')); fig.savefig(path.with_suffix('.png'), dpi=200)
    return path.with_suffix('.png')
