#!/usr/bin/env python3
"""读图：从几份数据里算出来的十件事，写出 dutu.html（图都是 SVG）。先跑完 parse、tiaowen、tongxing。"""
import collections, csv, json, re, subprocess, zlib, base64
from pathlib import Path
R = Path(__file__).resolve().parent.parent
C = json.load(open(R / 'data/cities.json'))['C']; by = {c['id']: c for c in C}
F = list(csv.DictReader(open(R / 'data/falv.csv', encoding='utf-8-sig')))
TX = json.loads((R / 'assets/d-tongxing.js').read_text()[10:-1])
SJ = json.loads(subprocess.run(['node', '-e', f"global.window=global;require('{R}/assets/d-shenjia.js');console.log(JSON.stringify(window.SJ))"], capture_output=True, text=True, check=True).stdout)
z = (R / 'assets/d-tiaowen-text.js').read_text(); TXT = zlib.decompress(base64.b64decode(z[12:-2]), -15).decode()
INK, ZHU, DIAN, G2, LU, HUANG, HONG, ZI, TU = '#1c211e', '#c4351d', '#1f4e6b', '#5c655f', '#8caa74', '#e6bd5b', '#d98a72', '#8d95c4', '#c8ab7c'
def T(x, y, s, a='start', f=14, c=INK, w=400, hui=False): return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{f}" fill="{c}" font-weight="{w}"' + (' style="font-family:var(--hui)"' if hui else '') + f'>{s}</text>'
def Rc(x, y, w, h, c, o=''): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, .6):.1f}" height="{h:.1f}" fill="{c}" {o}/>'
def Ln(x0, y0, x1, y1, c=INK, w=1, d=''): return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else '') + '/>'
def svg(h, b, label, w=720): return f'<div class="fig"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{b}</svg></div>'
def hbars(rows, fmt, mx=None, lab=150, w=720, rh=30, c=LU):
    mx = mx or max(v for _, v, *_ in rows); b = ''
    for i, (n, v, *k) in enumerate(rows):
        y = i * rh; b += T(lab - 10, y + 19, n, 'end') + Rc(lab, y + 5, (w - lab - 90) * v / mx, rh - 10, k[0] if k else c) + T(lab + (w - lab - 90) * v / mx + 8, y + 19, fmt(v), f=13, c=G2)
    return b
S = []
def sec(t, *p): S.append(f'<h2>{t}</h2>' + ''.join(q if q.startswith('<') else f'<p>{q}</p>' for q in p))

# 1 一只眼睛
L = [l for l in SJ['L'] if l.get('life')]
b = ''
for i, l in enumerate(L):
    v = l['v']['yan'] / l['life']; y = i * 44; b += T(140, y + 27, l['n'], 'end') + Rc(150, y + 10, 460, 24, '#e3e5d8') + Rc(150, y + 10, 460 * v, 24, '#6f93bd') + T(622, y + 27, f'{v * 100:.0f}%', f=14, c=G2)
b += Ln(380, 0, 380, 44 * len(L) + 4, ZHU, 1.4, '4 4') + T(380, 44 * len(L) + 20, '半条命', 'middle', 13, ZHU)
sec('一只眼睛，半条命', '从肯特到长安，隔着大半个世界，好几部法律给一只眼睛定了同一个价：杀一个人要赔的一半。', svg(44 * len(L) + 28, b, '五部法律里一只眼睛占一条人命的比例'),
    '唐律不赔钱，这里借赎铜来量：瞎人一目徒三年，合铜六十斤，死罪一百二十斤。理由大概很朴素：人有两只眼，都瞎了，就和死了差不多。', '<p class="note">只有同时写明人命价的五部可以这样比。见<a href="shenjia.html#p=yan">身价</a>。</p>')
# 2 拇指
rows = sorted(((l['n'], l['v']['f1'] / l['v']['f5']) for l in SJ['L'] if l['v'].get('f1')), key=lambda r: -r[1])
b = ''
for i, (n, v) in enumerate(rows):
    y = i * 34; b += T(150, y + 21, n, 'end')
    for k in range(int(v + .001)): b += f'<rect x="{162 + k * 44}" y="{y + 7}" width="38" height="18" rx="9" fill="{LU}" stroke="{INK}" stroke-width="1"/>'
    r = v - int(v + .001)
    if r > .05: b += f'<rect x="{162 + int(v) * 44}" y="{y + 7}" width="{38 * r:.0f}" height="18" rx="{min(9, 19 * r):.0f}" fill="{LU}" stroke="{INK}" stroke-width="1"/>'
    b += T(162 + max(1, v) * 44 + 12, y + 21, f'{v:.1f}'.replace('.0', '') + ' 根', f=13, c=G2)
sec('一根拇指换几根小指', '唐律和伊斯兰教法把十个手指看成一样的：手指就是手指。日耳曼人会算计：拇指握得住剑，食指拉得开弓。最会算的是今天的纽约州，一根拇指换五根小指。', svg(34 * len(rows) + 6, b, '各部法律里拇指与小指的价钱之比'), '两种态度到今天还在。一种问：一个人少了什么？另一种问：他还能干多少活？')
# 3 口气
D = collections.defaultdict(lambda: [0] * 5); KN = ['罚则条', '禁止条', '义务条', '许可条', '其他条']; KC = ['#c4604a', '#e3b54a', '#4e8f8b', '#a3bb74', '#d8d0b0']
for r in F:
    for i, k in enumerate(KN): D[r['部门']][i] += int(r[k])
b = ''; y = 26
for i, k in enumerate(['罚则', '禁止', '义务', '许可', '其他']): b += Rc(130 + i * 84, 4, 14, 14, KC[i]) + T(149 + i * 84, 16, k, f=13)
for d, v in sorted(D.items(), key=lambda q: -q[1][0] / sum(q[1])):
    x = 130; b += T(120, y + 20, d, 'end')
    for i, q in enumerate(v):
        w = 570 * q / sum(v); b += Rc(x, y + 5, w - 1.5, 22, KC[i]) + (T(x + w / 2, y + 20.5, f'{q / sum(v) * 100:.0f}%', 'middle', 12, '#fff' if i in (0, 2) else INK) if w > 34 else ''); x += w
    y += 33
ying, ke, bude = (TXT.count(w) for w in ('应当', '可以', '不得'))
sec('法律最爱说“应当”', f'把现行有效的 {len(F)} 部法律全部翻一遍，“应当”出现了 {ying:,} 次，“可以”{ke:,} 次，“不得”{bude:,} 次。人们以为法律是一堆禁令，其实它多半在派活：谁，应当在几天之内，把什么交给谁。', svg(y + 4, b, '八个法律部门里五种条文的比例'), '真正以罚为主的只有刑法一家。宪法和组织法里“其他”最多，因为它们忙着说明谁是谁。', '<p class="note">一条里占了几样的，归排在最前的一样。机器按词分类，会有分错的。见<a href="tiaowen.html">条文</a>。</p>')
# 4 只写过一次的词
W = [('公平', 0), ('正义', 0), ('幸福', 0), ('友谊', 0), ('妻子', 0), ('快乐', 0), ('宽恕', 0), ('孝', 0), ('丈夫', 0), ('爱情', 0), ('良心', 0), ('月亮', 0)]
b = ''
for i, (w, _) in enumerate(W):
    n = TXT.count(w); x, y = i % 4 * 180, i // 4 * 104; b += f'<rect x="{x + 4}" y="{y + 4}" width="168" height="92" fill="{"#fff" if n else "#e9ece2"}" stroke="{INK}" stroke-width="1"/>' + T(x + 20, y + 62, w, f=36, hui=True, c=INK if n else '#8b938b') + T(x + 158, y + 60, str(n), 'end', 26, ZHU if n < 2 else INK, 400)
sec('只写过一次的词', f'{len(TXT.replace(chr(1), "").replace(chr(2), "")) / 1e4:.0f} 万字里，“公平”写了 {TXT.count("公平")} 次，“正义”只有 {TXT.count("正义")} 次，每次都跟在“公平”后面。', svg(316, b, '十二个词在现行法律全文里出现的次数'),
    '“妻子”只出现一次，在刑法第二百五十九条：现役军人的妻子。“丈夫”一次也没有，法律说的是“夫妻”“配偶”和“一方”。“快乐”一次，给了幼儿园的孩子。“宽恕”一次，在民法典的继承编：做错事的继承人，如果老人原谅了他，还可以继承。', '<p class="note">可以自己去<a href="tiaowen.html#q=%E5%AE%BD%E6%81%95">寻字</a>。</p>')
# 5 越来越长
B = [('1999 年以前', 0, 1999), ('2000–2009', 2000, 2009), ('2010–2017', 2010, 2017), ('2018–2022', 2018, 2022), ('2023–2026', 2023, 2026)]
rows = []
for n, a, c in B: q = [int(r['字数']) for r in F if a <= int(r['公布或修改'][:4]) <= c]; rows.append((f'{n}（{len(q)} 部）', sum(q) / len(q)))
top = sorted((int(r['字数']) for r in F), reverse=True)
sec('新法律比旧法律长两倍', f'按公布或者最近一次修改的年份分开算，1999 年以前定下来、此后没有动过的法律平均 {rows[0][1]:,.0f} 字，2023 年以后的平均 {rows[-1][1]:,.0f} 字。', svg(30 * 5 + 6, hbars(rows, lambda v: f'{v:,.0f} 字', lab=190, c=ZI), '各年份法律的平均字数'),
    f'最长的十部占了全部字数的 {sum(top[:10]) / sum(top) * 100:.0f}%。第一名是 2026 年的生态环境法典，十五万六千字，比民法典还多六成。', '<p class="note">短的旧法律可能正因为短、管的事少，才一直不必改；所以这不全是“越写越啰嗦”。</p>')
# 6 一月一日
mo = collections.Counter(r['施行'][5:] for r in F); days = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; b = ''; x = 30; H = 150; mx = max(mo.values())
for m in range(12):
    b += T(x + days[m] * .9, H + 34, f'{m + 1}月', 'middle', 12.5, G2)
    for d_ in range(days[m]):
        n = mo.get(f'{m + 1:02d}-{d_ + 1:02d}', 0)
        if n: b += Rc(x, H + 14 - n / mx * H, 1.55, n / mx * H, ZHU if n > 20 else LU)
        x += 1.8
b = Ln(30, H + 14, 690, H + 14) + b + T(38, 26, f'1月1日，{mo["01-01"]} 部', f=13, c=ZHU) + T(30 + 1.8 * 182 + 8, H + 14 - mo['07-01'] / mx * H + 4, f'7月1日，{mo["07-01"]} 部', f=13, c=ZHU)
sec('法律喜欢在元旦生效', f'五部现行法律里就有一部从 1 月 1 日开始施行。其余的也爱挑月初，好让各地的机关有一个整齐的起点。', svg(H + 42, b, '一年里每一天开始施行的法律有几部'), '民法典是 2021 年 1 月 1 日。德国民法典是 1900 年 1 月 1 日，零点。')
# 7 走得快
rows = []
for r in TX['r']:
    y = sorted(r['d'].values())
    if len(y) >= 98: rows.append((r['t'], y[97] - y[0], '#5b66a8' if r['kind'] == '约' else '#5d8a55'))
rows.sort(key=lambda q: q[1]); half = [r['t'] for r in TX['r'] if len(r['d']) < 98]
b = Rc(170, 2, 14, 14, '#5b66a8') + T(190, 14, '条约', f=13) + Rc(240, 2, 14, 14, '#5d8a55') + T(260, 14, '各国自己的法律', f=13) + '<g transform="translate(0 24)">' + hbars(rows, lambda v: f'{v} 年', lab=170) + '</g>'
sec('保护孩子用了一年，不杀人用了一百五十一年', '从第一个国家采用，到联合国会员国过半，最快的是儿童权利公约，只用了一年；最慢的是废除死刑。', svg(30 * len(rows) + 30, b, '各条规则从第一个国家走到过半国家用的年数'),
    f'条约跑得快，因为签字便宜；要各国动自己的法律，就得慢慢磨。{"、".join(half)}还没有走到一半。', '<p class="note">以 193 个会员国加两个观察员国为分母，98 国算过半。见<a href="tongxing.html#v=kuai">通行</a>。</p>')
# 8 先例的寿命
Q = [('dredscott', '斯科特案'), ('plessy', '普莱西案'), ('lochner', '洛克纳案'), ('schenck', '申克案'), ('olmstead', '奥姆斯特德案'), ('humphrey', '汉弗莱案'), ('gobitis', '戈比蒂斯案'), ('roe', '罗案'), ('bakke', '巴基案'), ('chevron', '谢弗林案')]
X = lambda y: 130 + (y - 1850) / 180 * 540; b = ''
for y in range(1860, 2030, 20): b += Ln(X(y), 6, X(y), 36 * len(Q) + 8, '#dde2da') + T(X(y), 36 * len(Q) + 26, str(y), 'middle', 12.5, G2)
for i, (k, n) in enumerate(Q):
    c = by[k]; y = i * 36 + 26; b += T(118, y + 4, n, 'end') + Ln(X(c['y']), y, X(c['end']), y, HUANG, 13) + f'<path transform="translate({X(c["end"]):.1f} {y}) scale(.36)" d="M-26 -4Q-12 6 -8 24Q6 -12 36 -32Q4 -4 -5 32Q-12 33 -15 23Q-18 8 -26 -4Z" fill="{ZHU}"/>' + T(X(c['y']) - 6, y + 4, '', 'end') + (T((X(c['y']) + X(c['end'])) / 2, y + 4.5, f"{c['end'] - c['y']}年", 'middle', 12) if c['end'] - c['y'] > 12 else T(X(c['end']) + 18, y + 4.5, f"{c['end'] - c['y']}年", f=12))
rec = [k for k, _ in Q if by[k]['end'] >= 2020]
sec('先例也会老死', '判例法说，前面怎样判，后面就怎样判。可是图上被朱笔勾掉的美国先例，短的活了三年，长的活了九十一年。', svg(36 * len(Q) + 34, b, '十件被推翻的美国最高法院先例，从判决到被推翻'),
    f'2022 年到 2026 年，罗案、巴基案、谢弗林和汉弗莱接连倒下，每一件都已经活了四十年以上。', '<p class="note">十件是从图上挑的，不是全部。巴基案的录取办法 2023 年被实际上推翻，多数意见没有用“推翻”两个字；斯科特案由宪法修正案推翻；洛克纳案以 1937 年西海岸旅馆案为止。</p>')
# 9 引用
rows = sorted(((r['法律'].replace('中华人民共和国', ''), int(r['被引用'])) for r in F), key=lambda q: -q[1])[:10]
sec('别的法律都在找谁', '法律写到一半，常常说“依照某某法处理”，把球踢给另一部。被点名最多的不是宪法，也不是民法典，是管打官司、管税、管治安的那几部。', svg(30 * 10 + 4, hbars(rows, lambda v: f'{v} 部点名', lab=170, c=TU), '被其他法律点名引用最多的十部法律'), '法律像一座城：最忙的不是纪念碑，是十字路口。', '<p class="note">只数写出全名的引用。</p>')
# 10 最大的田
rows = [(c['n'], c['inf']) for c in sorted(C, key=lambda c: -c['inf'])[:10]]
XI = {'古': TU, '罗': LU, '普': HUANG, '中': HONG, '教': '#5f9a92', '国': ZI, '他': '#bd96b6'}
rows = [(c['n'], c['inf'], XI[c['xi']]) for c in sorted(C, key=lambda c: -c['inf'])[:10]]
sec('两千五百年前的十二块铜板', f'图上 {len(C)} 丘田里，后来的人接得最多的是十二表法。它早就熔掉了，全文也没有留下来，可是时效、口约、诉讼格式和家父权都从那里起头。', svg(30 * 10 + 4, hbars(rows, lambda v: f'{v:.0f} 分', lab=190), '后来接续最多的十条'), '<p class="note">直接接着它的记一分，隔一层减半，再隔一层再减半；驳它的打六折。这是在本项目自己选的条目里数出来的，年代越早越占便宜，只能当作这张图的地形，不能当作法学的排名。见<a href="index.html#c=twelve">疆域</a>。</p>')

import sys; sys.path.insert(0, str(R / 'tools')); from page import page
main = f'''<article><p class="lead">前面几张图里有 {len(C)} 条法律、案子和学说，九部法律的身体价目，{len(F)} 部现行法律的全文，和 195 个国家采用十七条规则的年份。放在一起数一数，数出十件事。</p>{"".join(S)}</article>'''
(R / 'dutu.html').write_text(page('dutu.html', '读图', '一只眼睛值半条命；法律最爱说“应当”；“妻子”在全部现行法律里只出现过一次。从数据里数出来的十件事。', 'doc', main, []))
print('写好', len(S), '节')
