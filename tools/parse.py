#!/usr/bin/env python3
"""读 data/ 里的文本，查错，算每丘田的大小，写出 data/cities.json 和 data/cities.csv。

一行一丘：id|名|年|人|法系|种类|承|对|说明（“承”与“说明”之间允许多几格，都算“对”）
“对”里写的可以是：
  id    比自己早 → 驳它；比自己晚 → 自己被它取代
  !id   废了它
  年份  自己到那一年为止
"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / 'data'
XI = dict(古='古代', 罗='罗马与大陆', 普='普通法', 中='中国', 教='宗教法', 国='国际', 他='其他地区')
LEI = dict(法='法典与法令', 案='案子', 说='学说', 约='条约', 制='制度与习惯')

wei = []
for l in (D / 'wei.txt').read_text().splitlines():
    if l and l[0] != '#':
        no, zi, name, bank, line, txt = l.split('|')
        assert zi in line, (zi, line)
        wei.append(dict(no=no, zi=zi, name=name, bank=bank, line=line, txt=txt))

C, by, err = [], {}, []
for wi, w in enumerate(wei):
    f = next((D / 'cities').glob(w['no'] + '-*.txt'))
    for ln, l in enumerate(f.read_text().splitlines(), 1):
        if not l.strip():
            continue
        p = l.rstrip('|').split('|')
        if len(p) < 9:
            err.append(f'{f.name}:{ln} 只有 {len(p)} 格'); continue
        c = dict(id=p[0], n=p[1], y=int(p[2]), who=p[3], xi=p[4], lei=p[5], w=wi,
                 up=[x for x in p[6].split(',') if x],
                 vs=[x for q in p[7:-1] for x in q.split(',') if x], txt=p[-1])
        if c['xi'] not in XI or c['lei'] not in LEI: err.append(f'{f.name}:{ln} 法系/种类 {p[4]}{p[5]}')
        if c['id'] in by: err.append(f'{f.name}:{ln} 重名 {c["id"]}')
        by[c['id']] = c; C.append(c)

for c in C:
    c['bo'], c['fei'], c['end'], c['endby'] = [], [], None, None
for l in (D / 'bulian.txt').read_text().splitlines():      # 补的线：id|承|驳
    if l and l[0] != '#':
        a, u, v = l.split('|')
        assert a in by, a
        by[a]['up'] += [x for x in u.split(',') if x and x not in by[a]['up']]
        by[a]['vs'] += [x for x in v.split(',') if x and x not in by[a]['vs']]
for c in C:
    for u in c['up']:
        if u not in by: err.append(f'{c["id"]} 承 {u} 不存在')
        elif by[u]['y'] > c['y']: err.append(f'{c["id"]}({c["y"]}) 承 {u}({by[u]["y"]}) 年代倒了')
    c['up'] = [u for u in c['up'] if u in by and by[u]['y'] <= c['y']]
    for v in c['vs']:
        if re.fullmatch(r'-?\d+', v):
            c['end'] = int(v); continue
        kill = v[0] == '!'; v = v.lstrip('!')
        if v not in by: err.append(f'{c["id"]} 对 {v} 不存在'); continue
        t = by[v]
        if t['y'] > c['y'] and c['lei'] == '说':      # 学说没有废不废，只有驳不驳
            t['bo'].append(c['id'])
        elif t['y'] > c['y']:
            c['end'], c['endby'] = t['y'], v
        elif kill:
            c['fei'].append(v)
            if t['end'] is None or t['endby'] is None: t['end'], t['endby'] = c['y'], c['id']
        else: c['bo'].append(v)
for c in C:                       # 被取代的，补一条“废”的线
    if c['endby'] and c['id'] not in by[c['endby']]['fei']: by[c['endby']]['fei'].append(c['id'])
if err: print('\n'.join(err)); sys.exit(1)

# 大小：后来有多少条接着它。直接的记 1，隔一层 1/2，再隔一层 1/4；驳它、废它也算一半
kids = defaultdict(set)
for c in C:
    for u in c['up']: kids[u].add((c['id'], 1.0))
    for v in c['bo'] + c['fei']: kids[v].add((c['id'], .6))
for c in C:
    seen, layer, s, k = {c['id']}, {c['id']: 1.0}, 0, 1.0
    for _ in range(3):
        nx = {}
        for a, wa in layer.items():
            for b, wb in kids[a]:
                if b not in seen: nx[b] = max(nx.get(b, 0), wa * wb)
        s += k * sum(nx.values()); seen |= set(nx); layer = nx; k /= 2
    c['inf'] = round(s, 3); c['a'] = round(1 + min(s, 14) ** .8 * .62, 3)
    c['kids'] = sorted((b for b, _ in kids[c['id']]), key=lambda b: by[b]['y'])

# 字号：圩的字 + 开垦先后
for wi in range(len(wei)):
    for i, c in enumerate(sorted((c for c in C if c['w'] == wi), key=lambda c: c['y'])): c['hao'] = i + 1

def rows(f): return [l.split('|') for l in (D / f).read_text().splitlines() if l and l[0] != '#']
shidai = [dict(a=int(a), b=int(b), t=t, x=x) for a, b, t, x in rows('shidai.txt')]
gongan = []
for l in (D / 'gongan.txt').read_text().splitlines():
    if not l or l[0] == '#': continue
    a, b = l.split('|')
    if a[0] == '=': gongan.append(dict(t=a[1:], x=b, s=[]))
    else:
        assert a in by, a
        gongan[-1]['s'].append([a, b])
json.dump(dict(wei=wei, xi=XI, lei=LEI, C=C, shidai=shidai, gongan=gongan), open(D / 'cities.json', 'w'), ensure_ascii=False, indent=0)
with open(D / 'cities.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow('编号 名称 年份 人或地 圩 法系 种类 终止年 被何者取代 承 驳 废 说明'.split())
    N = lambda L: '、'.join(by[x]['n'] for x in L)
    for c in C:
        w.writerow([f"{wei[c['w']]['zi']}字{c['hao']}号", c['n'], c['y'], c['who'], wei[c['w']]['name'], XI[c['xi']], LEI[c['lei']],
                    c['end'] if c['end'] is not None else '', by[c['endby']]['n'] if c['endby'] else '', N(c['up']), N(c['bo']), N(c['fei']), c['txt']])
E = sum(len(c['up']) for c in C); B = sum(len(c['bo']) for c in C); F = sum(len(c['fei']) for c in C)
print(len(C), '丘', len(wei), '圩；承', E, '驳', B, '废', F, '；已废', sum(c['end'] is not None for c in C))
if '-v' in sys.argv:
    from collections import Counter
    print(Counter(c['xi'] for c in C), Counter(c['lei'] for c in C), Counter(wei[c['w']]['name'] for c in C))
    for c in sorted(C, key=lambda c: -c['inf'])[:30]: print(c['n'], c['inf'], c['a'], end='; ')
    print(); print('最长说明', sorted(((len(c['txt']), c['id']) for c in C))[-3:], '最长名', sorted(((len(c['n']), c['n']) for c in C))[-12:])
