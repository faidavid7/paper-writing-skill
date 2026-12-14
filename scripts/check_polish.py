"""確認潤稿沒有動到內容。比對潤稿前後的 .tex／.md。

用法：python scripts/check_polish.py <潤稿前資料夾> <潤稿後資料夾>
「錯誤」要修到沒有。「要看」不一定錯，每一項都要在修改表說明。它只比對文字，不懂意思；意思由低層 critic 比對。
"""
from collections import Counter
from pathlib import Path
import argparse, re, sys

MATH = re.compile(r'\\begin\{((?:equation|align|gather|multline|eqnarray)\*?)\}(.*?)\\end\{\1\}|\\\[(.*?)\\\]|\$\$(.*?)\$\$', re.S)
TABLE = re.compile(r'\\begin\{(tabular[xy*]?|longtable)\}(.*?)\\end\{\1\}', re.S)
LAYOUT = re.compile(r'\\(?:includegraphics|resizebox|scalebox|[vh]space\*?|setlength|renewcommand|newcommand|documentclass|usepackage|input|include|multicolumn|cmidrule|rule|fontsize)(?:\([^)]*\))?(?:\s*\[[^\]]*\]|\s*\{[^{}]*\})*')
STRONG = ['state-of-the-art', 'significant', 'guarantee', 'prove', 'always', 'any', 'all', 'robust', 'general', 'first', 'novel', 'solve', 'eliminate', 'because', 'superior', '顯著', '保證', '證明', '所有', '任何', '首次', '最佳']
NEGATIVE = ['not', 'no', 'fail', 'cannot', 'only', 'worse', 'limitation', '不', '沒', '只', '失敗', '限制']

def read(folder):
    files = [p for p in sorted(Path(folder).rglob('*')) if p.suffix in ('.tex', '.md')]
    if not files: raise SystemExit(f'找不到 .tex 或 .md：{folder}')
    return re.sub(r'(?<!\\)%.*', '', '\n'.join(p.read_text(encoding='utf-8') for p in files)) if any(p.suffix == '.tex' for p in files) else '\n'.join(p.read_text(encoding='utf-8') for p in files)

def squash(s): return re.sub(r'\\(?:nonumber|notag|label\{[^}]*\}|\\)|[\s&]', '', s)

def numbers(s): return Counter(n.replace('{,}', '').replace(',', '') for n in re.findall(r'(?<![\w.])\d+(?:(?:,|\{,\})\d{3})*(?:\.\d+)?', s))

def facts(s):
    keys = lambda pat: Counter(k.strip() for m in re.findall(pat, s) for k in m.split(','))
    f = {'引用': keys(r'\\[cC]ite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}') + Counter(re.findall(r'(?<!\w)@([\w:-]+)', s)), 'label': keys(r'\\label\{([^}]*)\}')}
    f['公式'] = Counter(squash(''.join(m.groups('')[1:])) for m in MATH.finditer(s))
    rows = [r for m in TABLE.finditer(s) for r in re.split(r'\\\\', re.sub(r'^\s*(?:\[[^\]]*\])?(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})+', '', m[2]))]
    rows += [l for l in s.splitlines() if re.match(r'\s*\|', l) and not re.fullmatch(r'[\s|:-]+', l)]
    # 一列的數字連順序一起比：數字搬到別的方法底下也抓得到
    f['表格列'] = Counter(x for x in ('|'.join(numbers_in_order(r)) for r in rows) if x)
    rest = LAYOUT.sub(' ', TABLE.sub(' ', MATH.sub(' ', s)))
    f['行內數學'] = Counter(re.sub(r'\s', '', m) for m in re.findall(r'(?<![\\$])\$([^$]+)\$(?!\$)', rest))
    rest = re.sub(r'\\(?:[cC]ite\w*\*?(?:\[[^\]]*\])*|label|[a-zA-Z]*ref|url|href)\{[^}]*\}', ' ', rest)
    f['數字'] = numbers(rest)
    low = rest.lower()
    f['詞'] = Counter({w: len(re.findall(r'\b' + w if w.isascii() else w, low)) for w in STRONG + NEGATIVE})
    return f

def numbers_in_order(row):
    name = re.sub(r'\\[a-zA-Z]+|[{}$\s]', '', re.split(r'(?<!\\)&|\|', row.strip().strip('|'))[0])
    nums = re.findall(r'-?\d+(?:\.\d+)?', LAYOUT.sub(' ', row))
    return [name, *nums] if nums else []

def compare(before, after):
    a, b, errors, look = facts(read(before)), facts(read(after)), [], []
    for k in ('數字', '引用', 'label', '公式', '表格列', '行內數學'):
        lost, new = sorted(set(a[k]) - set(b[k])), sorted(set(b[k]) - set(a[k]))
        out = look if k == '行內數學' else errors
        out += [f'{k}不見了：{x}' for x in lost] + [f'{k}是新的：{x}' for x in new]
        if k in ('公式', '表格列', '數字'): look += [f'{k}出現次數 {a[k][x]} → {b[k][x]}：{x}' for x in sorted(set(a[k]) & set(b[k])) if a[k][x] != b[k][x]]
    look += [f'強的用詞變多 {a["詞"][w]} → {b["詞"][w]}：{w}' for w in STRONG if b['詞'][w] > a['詞'][w]]
    look += [f'否定或限制的用詞變少 {a["詞"][w]} → {b["詞"][w]}：{w}' for w in NEGATIVE if b['詞'][w] < a['詞'][w]]
    return errors, look

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('before'); p.add_argument('after'); p = p.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    errors, look = compare(p.before, p.after)
    print(f'錯誤 {len(errors)} 項', *['- ' + e for e in errors], f'要看 {len(look)} 項', *['- ' + e for e in look], sep='\n')
    sys.exit(bool(errors))
