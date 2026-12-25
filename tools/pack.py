#!/usr/bin/env python3
"""把 cities.json 和 layout.json 合成网页用的 assets/d-jiangyu.js"""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
d = json.load(open(R / 'data/cities.json')); L = json.load(open(R / 'data/layout.json'))
C = sorted(d['C'], key=lambda c: c['y']); ix = {c['id']: i for i, c in enumerate(C)}
SHORT = {'04': '法律人', '05': '社会', '20': '市场', '22': '劳动', '25': '战争', '26': '无主地', '27': '国籍'}
o = []
for c in C:
    i = c['id']; p = L['p'][i]; q = [round(v * 10) for v in p]
    for k in range(len(q) - 1, 1, -1): q[k] -= q[k - 2]                # 差分，省一半
    o.append([i, c['n'], c['y'], c['who'], c['xi'], c['lei'], c['w'], c['hao'], c['end'], ix.get(c['endby']), [ix[u] for u in c['up']], [ix[u] for u in c['bo']], [ix[u] for u in c['fei']],
              c['txt'], q, L['lab'][i], [ix[z] if z[0] != '~' else z for z in L['zhi'][i]]])
out = dict(C=o, W=[dict(z=w['zi'], n=w['name'], s=SHORT.get(w['no'], w['name']), b=w['bank'], l=w['line'], x=w['txt'], p=L['wei'][k]['p'], c=L['wei'][k]['c']) for k, w in enumerate(d['wei'])], X=d['xi'], K=d['lei'], S=d['shidai'],
           G=[dict(t=g['t'], x=g['x'], s=[[ix[a], b] for a, b in g['s']]) for g in d['gongan']], bb=L['bb'], sh=L['sh'], rv=L['river'])
(R / 'assets/d-jiangyu.js').write_text('window.D=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
print((R / 'assets/d-jiangyu.js').stat().st_size // 1000, 'KB')
