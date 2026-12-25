#!/usr/bin/env python3
"""一条规则从一国走到全世界：每国哪一年采用。
用法：python3 tools/tongxing.py <放各数据仓库的目录> ；先用 pyreadr 从 V-Dem 取出 /tmp/vd.csv（见 tools/README.md）
"""
import csv, json, math, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from babel import Locale
R = Path(__file__).resolve().parent.parent; S = Path(sys.argv[1])
W = json.load(open(S / 'npm/node_modules/world-countries/countries.json')); zh = Locale('zh').territories
CT = [c for c in W if (c.get('unMember') and c['cca3'] != 'VAT') or c['cca3'] in ('PSE', 'VAT')]
iso = {c['cca3'] for c in CT}; two = {c['cca2']: c['cca3'] for c in CT}
ZH = dict(PSE='巴勒斯坦', COD='刚果（金）', COG='刚果（布）', GBR='英国', USA='美国', KOR='韩国', PRK='朝鲜', CAF='中非', BIH='波黑', ARE='阿联酋', VCT='圣文森特', KNA='圣基茨', STP='圣多美', PNG='巴新', DOM='多米尼加', DMA='多米尼克', TTO='特立尼达', ATG='安提瓜', FSM='密克罗尼西亚', MKD='北马其顿', VAT='梵蒂冈', SWZ='斯威士兰', TLS='东帝汶', CPV='佛得角', MMR='缅甸')
name = {c['cca3']: ZH.get(c['cca3']) or zh.get(c['cca2']) for c in CT}
en = {}
def k(s): return re.sub(r'[^a-z]', '', re.sub(r'\(.*?\)|the | and |of ', '', s.lower()))
for c in CT:
    for n in [c['name']['common'], c['name']['official'], *c['altSpellings']]: en.setdefault(k(n), c['cca3'])
en.update({k(a): b for a, b in {'Viet Nam': 'VNM', 'Democratic Republic of the Congo': 'COD', 'Congo, Republic of': 'COG', 'Congo': 'COG', "Democratic People's Republic of Korea": 'PRK', "Lao People's Democratic Republic": 'LAO', 'Republic of Moldova': 'MDA', 'Republic of Korea': 'KOR', 'State of Palestine': 'PSE', 'Holy See': 'VAT', 'Holy See ': 'VAT', 'Cabo Verde': 'CPV', 'Cape Verde': 'CPV', 'Swaziland': 'SWZ', 'The former Yugoslav Republic of Macedonia': 'MKD', 'Micronesia': 'FSM', "Côte d'Ivoire": 'CIV', 'Cote d Ivoire': 'CIV', 'Turkey': 'TUR', 'Türkiye': 'TUR', 'Czech Republic': 'CZE', 'United Republic of Tanzania': 'TZA', 'Saint Vincent and the Grenadines': 'VCT', 'Timor-Leste': 'TLS', 'United Kingdom of Great Britain and Northern Ireland': 'GBR', 'Sao Tome and Principe': 'STP', 'São Tomé and Príncipe': 'STP', 'Brunei Darussalam': 'BRN', 'Libyan Arab Jamahiriya': 'LBY', 'Myanmar': 'MMR', 'Macedonia': 'MKD', 'East Timor': 'TLS', 'Republic of the Congo': 'COG', 'Libya': 'LBY', 'St. Kitts and Nevis': 'KNA', 'St. Lucia': 'LCA', 'St. Vincent and the Grenadines': 'VCT'}.items()})
skipped = set()
def un(no):                                               # UN Treaty Collection，2013–2015 年抓取
    o = {}
    for r in csv.reader(open(S / f'untreaties/treaties/{no}.csv', encoding='utf-8')):
        if r[0].startswith('Participant'): continue
        nm = re.sub(r'[\d,\s]+$', '', r[0].strip()); c = en.get(k(nm))
        y = [int(v) for q in r[1:] for v in re.findall(r'\b(1[89]\d\d|20\d\d)\b', q)] if len(r) == 2 else [int(v) for v in re.findall(r'\b(19\d\d|20\d\d)\b', r[-1])]
        if not c: skipped.add(nm); continue
        if y: o[c] = y[0]
    return o
def wp(f, hr=False):                                      # world-politics-datalab
    o = {}
    for r in csv.DictReader(open(S / f, encoding='utf-8-sig')):
        y = r.get('year ratification or accession') or r.get('year_ratification_accession') or ''; c = two.get((r['iso2'] or 'NA').strip()) or en.get(k(r['member']))
        if y.strip().isdigit() and c: o[c] = int(y)
    return o
def lst(s): return {en[k(a)] if len(a) != 3 or not a.isupper() else a: int(b) for a, b in (q.strip().rsplit(':', 1) for q in s.split(';') if q.strip())}
vd = pd.read_csv('/tmp/vd.csv')
def last(v, cond):                                        # 最后一次变成“是”并一直保持到今天的那一年
    o, no = {}, set()
    for c, g in vd.dropna(subset=[v]).groupby('country_text_id'):
        if c not in iso: continue
        g = g.sort_values('year'); ok = cond(g[v]).values; y = g.year.values
        if not ok[-1]: no.add(c); continue
        i = len(ok) - 1
        while i > 0 and ok[i - 1]: i -= 1
        o[c] = int(y[i])
    return o, iso - set(o) - no
suf, suf_na = last('v2elsuffrage', lambda s: s >= 98); age, age_na = last('v2elage', lambda s: s <= 18)
DP = lst('''Angola:1992; Benin:2012; Burundi:2009; Cape Verde:1981; Central African Republic:2022; Chad:2020; Republic of the Congo:2015; Djibouti:1995; Gabon:2010; Guinea:2017; Guinea-Bissau:1993; Ivory Coast:2000; Madagascar:2014; Mauritius:1995; Mozambique:1990; Namibia:1990; Rwanda:2007; Sao Tome and Principe:1990; Senegal:2004; Seychelles:1993; Sierra Leone:2021; South Africa:1995; Togo:2009; Zambia:2023;
Argentina:2009; Bolivia:2009; Canada:1999; Colombia:1910; Costa Rica:1877; Dominican Republic:1924; Ecuador:1906; Haiti:1987; Honduras:1956; Mexico:2005; Nicaragua:1979; Panama:1918; Paraguay:1992; Suriname:2015; Uruguay:1907; Venezuela:1863;
Armenia:1998; Azerbaijan:1998; Bhutan:2004; Cambodia:1989; Cyprus:2002; Timor-Leste:2002; Georgia:2006; Kazakhstan:2021; Kyrgyzstan:2007; Lebanon:2026; Mongolia:2017; Nepal:1997; Philippines:2006; Turkey:2004; Turkmenistan:1999; Uzbekistan:2008;
Albania:2007; Andorra:1990; Austria:1968; Belgium:1996; Bosnia and Herzegovina:1998; Bulgaria:1998; Croatia:1991; Czech Republic:1990; Denmark:1978; Estonia:1998; Finland:1972; France:1981; Germany:1987; Greece:2004; Hungary:1990; Iceland:1928; Ireland:1990; Italy:1994; Latvia:2012; Liechtenstein:1989; Lithuania:1998; Luxembourg:1979; Malta:2000; Moldova:2005; Monaco:1962; Montenegro:1995; Netherlands:1982; North Macedonia:1991; Norway:1979; Poland:1998; Portugal:1976; Romania:1990; San Marino:1865; Serbia:1995; Slovakia:1990; Slovenia:1991; Spain:1995; Sweden:1973; Switzerland:1992; Ukraine:2000; United Kingdom:1998; Holy See:1969;
Australia:1985; New Zealand:1989; Fiji:2015; Nauru:2016; Papua New Guinea:2022; Samoa:2004; Solomon Islands:1978; Vanuatu:1980; Kiribati:1979; Tuvalu:1978; Marshall Islands:1986; Micronesia:1986; Palau:1994''')
SSM = lst('''Netherlands:2001; Belgium:2003; Spain:2005; Canada:2005; South Africa:2006; Norway:2009; Sweden:2009; Portugal:2010; Iceland:2010; Argentina:2010; Denmark:2012; Uruguay:2013; Brazil:2013; France:2013; New Zealand:2013; United Kingdom:2020; Luxembourg:2015; United States:2015; Ireland:2015; Finland:2017; Malta:2017; Germany:2017; Australia:2017; Austria:2019; Ecuador:2019; Costa Rica:2020; Chile:2022; Switzerland:2022; Slovenia:2022; Cuba:2022; Mexico:2022; Andorra:2023; Estonia:2024; Greece:2024; Liechtenstein:2025; Thailand:2025''')
CP = lst('''Sweden:1979; Finland:1983; Norway:1987; Austria:1989; Cyprus:1994; Denmark:1997; Latvia:1998; Croatia:1999; Bulgaria:2000; Germany:2000; Israel:2000; Turkmenistan:2002; Iceland:2003; Ukraine:2004; Romania:2004; Hungary:2005; Greece:2006; Netherlands:2007; New Zealand:2007; Portugal:2007; Uruguay:2007; Venezuela:2007; Chile:2007; Spain:2007; Togo:2007; Costa Rica:2008; Moldova:2008; Luxembourg:2008; Liechtenstein:2008; Poland:2010; Tunisia:2010; Kenya:2010; Republic of the Congo:2010; Albania:2010; South Sudan:2011; North Macedonia:2013; Cape Verde:2013; Honduras:2013; Malta:2014; Brazil:2014; Bolivia:2014; Argentina:2014; San Marino:2014; Nicaragua:2014; Estonia:2014; Andorra:2014; Benin:2015; Ireland:2015; Peru:2015; Mongolia:2016; Montenegro:2016; Paraguay:2016; Slovenia:2016; Lithuania:2017; Nepal:2018; France:2019; South Africa:2019; Japan:2020; Georgia:2020; Seychelles:2020; Guinea:2021; Colombia:2021; South Korea:2021; Cuba:2022; Zambia:2022; Mauritius:2022; Laos:2023; Tajikistan:2024; Thailand:2025; Czech Republic:2026; Switzerland:2025''')
add = lambda d, s: {**d, **{a: b for a, b in lst(s).items() if a not in d}}
hr, mp = 'humanrights-treaties-ratification-status/hr_status_', 'mapping_un_treaties/'
def drop(d, *c): return {a: b for a, b in d.items() if a not in c}
RULES = [
 dict(id='xuan', t='人人有选票', kind='内', y0=1893, d=suf, na=suf_na, src='V-Dem', x='男女不论财产、种族、识不识字，只要成年，法律上都有投票权。新西兰1893年先走了一步。美国要到1965年的投票权法以后才算数，瑞士女人等到1971年。', why='算的是法律上有权投票的成年公民占到98%的那一年，不管选举公不公平、有没有选举。'),
 dict(id='shiba', t='十八岁就能投票', kind='内', y0=1853, d=age, na=age_na, src='V-Dem', x='二十世纪中叶大多数国家还是二十一岁。“够岁数打仗，就够岁数投票”，七十年代一口气降了下来。', why='全国选举的最低投票年龄不高于18岁，并一直保持到今天。'),
 dict(id='sixing', t='废除死刑', kind='内', y0=1863, d=DP, na=set(), src='维基百科', x='委内瑞拉第一个，之后一百年里只有十来个国家跟上。真正快起来是1989年以后。', why='对一切犯罪都废除。只对普通犯罪废除的（如巴西、以色列、津巴布韦），和多年不执行但没有废除的，不算。'),
 dict(id='tongxing', t='同性可以结婚', kind='内', y0=2001, d=SSM, na=set(), src='维基百科', x='从荷兰的一个午夜开始。二十五年，走到三十六个国家，绝大多数在欧洲和美洲。', why='全国都可以登记的那一年。英国以北爱尔兰2020年、墨西哥以最后一个州2022年算。台湾地区2019年起可以登记，它不是联合国会员国，图上没有它的格子。尼泊尔由法院命令登记、政府不承认，没有算。'),
 dict(id='tifa', t='不许打孩子', kind='内', y0=1979, d=CP, na=set(), src='维基百科', x='在学校、在牢里、在家里，都不许。瑞典1979年写进法律时，牛奶盒上印着说明。', why='在一切场合全面禁止体罚儿童，包括家里。瑞士2025年通过，捷克2026年生效。'),
 dict(id='miezhong', t='灭绝种族罪公约', kind='约', y0=1948, d=add(un('4-1'), 'Malta:2014; Tajikistan:2015; Malawi:2017; Benin:2017; Turkmenistan:2018; Mauritius:2019; Dominica:2019; Zambia:2022'), na=set(), src='联合国条约集', x='1948年12月9日，比《世界人权宣言》还早一天。美国等了四十年才批准。', why='批准、加入或继承的年份。'),
 dict(id='nanmin', t='难民公约', kind='约', y0=1951, d=un('5-2'), na=set(), src='联合国条约集', x='不把逃命的人推回去。南亚、中东的许多国家至今没有加入，尽管收留的难民很多。', why='只看1951年的公约，不含1967年议定书。'),
 dict(id='zhongcai', t='承认外国仲裁', kind='约', y0=1958, d=add(un('22-1'), 'Democratic Republic of the Congo:2014; Andorra:2015; Comoros:2015; Angola:2017; Sudan:2018; Cabo Verde:2018; Papua New Guinea:2019; Maldives:2019; Seychelles:2020; Palau:2020; Ethiopia:2020; Tonga:2020; Sierra Leone:2020; Belize:2021; Malawi:2021; Iraq:2021; Turkmenistan:2022; Suriname:2022; Timor-Leste:2023'), na=set(), src='联合国条约集', x='《纽约公约》。生意人最喜欢的一部条约：官司不用在对方家里打，赢了到哪里都能要到钱。', why='批准、加入或继承的年份。'),
 dict(id='gongmin', t='公民权利公约', kind='约', y0=1966, d={**wp(hr + 'iccpr.csv'), **un('4-4')}, na=set(), src='联合国条约集', x='言论、集会、公正审判。中国1998年签了字，还没有批准。', why='批准、加入或继承的年份；只签字的不算。'),
 dict(id='funv', t='消除对妇女歧视公约', kind='约', y0=1979, d={**wp(hr + 'cedaw.csv'), **un('4-8')}, na=set(), src='联合国条约集', x='几乎所有国家都加入了，也是附带保留最多的一部。美国卡特总统签了字，参议院四十多年没有表决。', why='批准、加入或继承的年份，不管附了什么保留。'),
 dict(id='xiaoshou', t='国际货物销售合同公约', kind='约', y0=1980, d=add(un('10-10'), 'Congo:2014; Madagascar:2014; Guyana:2014; Viet Nam:2015; Azerbaijan:2016; Bahrain:2013; Fiji:2017; Costa Rica:2017; Cameroon:2017; State of Palestine:2017; North Korea:2019; Laos:2019; Guatemala:2019; Liechtenstein:2019; Portugal:2020; Rwanda:2023'), na=set(), src='联合国条约集', x='全世界一半以上的贸易用得上它。英国不肯加入，舍不得自己的合同法。', why='批准、加入或继承的年份。'),
 dict(id='haiyang', t='海洋法公约', kind='约', y0=1982, d=add(un('21-6'), 'State of Palestine:2015; Azerbaijan:2016; Rwanda:2023; San Marino:2024'), na=set(), src='联合国条约集', x='十二海里和二百海里。美国没有批准，海军却照着它巡航。', why='批准、加入或继承的年份。'),
 dict(id='chouyang', t='停用氟利昂', kind='约', y0=1987, d={**wp(mp + 'montreal_protocol_ozone_sept2023.csv'), **un('27-2-a')}, na=set(), src='联合国条约集', x='《蒙特利尔议定书》。跑得最快的规则之一，也是最听话的一条：臭氧洞真的在合拢。', why='批准、加入或继承的年份。'),
 dict(id='ertong', t='儿童权利公约', kind='约', y0=1989, d={**wp(hr + 'crc.csv'), **un('4-11')}, na=set(), src='联合国条约集', x='一年之内五十多国，六年走遍天下。全世界只剩一个国家没有批准：美国。', why='批准、加入或继承的年份。'),
 dict(id='dilei', t='禁用地雷', kind='约', y0=1997, d={**wp(mp + 'convention_anti_landmine_oct2022.csv'), **un('26-5')}, na=set(), src='联合国条约集', x='二十年里收掉了几千万颗。2025年，波罗的海三国、芬兰和波兰宣布退出，说邻居太危险。', why='批准、加入的年份；2025年宣布退出的五国仍按加入年份画，另外标出。', out=dict(EST=2025, LVA=2025, LTU=2025, FIN=2026, POL=2026)),
 dict(id='xingshi', t='国际刑事法院', kind='约', y0=1998, d={**wp(mp + 'rome_statute_icc.csv'), **un('18-10'), **lst('Kiribati:2019; Armenia:2023; Ukraine:2024')}, na=set(), src='联合国条约集', x='总统也可以抓。美国、俄国、中国、印度都不在里面；布隆迪、菲律宾、匈牙利先后退了出去。', why='批准或加入的年份；退出的国家到退出生效那年为止。', out=dict(BDI=2017, PHL=2019, HUN=2026)),
 dict(id='hewu', t='禁止核武器', kind='约', y0=2017, d=wp(mp + 'treaty_prohib_nuclear_weapons.csv'), na=set(), src='联合国条约集', x='没有核武器的国家约好了不要。九个有的，一个也没有来。', why='批准或加入的年份，数据到2023年前后。'),
]
Q = dict(un=lambda: None)
for r in RULES:
    assert set(r['d']) <= iso, (r['id'], set(r['d']) - iso)
    if r['id'] == 'xingshi': r['d'].setdefault('BDI', 2004); r['d'].setdefault('PHL', 2011)
print('没对上的参加方（历史国家、地区、欧盟等）', sorted(skipped))

# 一国一格，一样大。各洲分别排，按经纬度就近落格
def area(c):
    r, s = c['region'], c['subregion']
    if c['cca3'] in ('CYP', 'TUR', 'GEO', 'ARM', 'AZE'): return '亚洲'
    return {'Europe': '欧洲', 'Asia': '亚洲', 'Africa': '非洲', 'Oceania': '大洋洲', 'Americas': '美洲'}[r]
fixll = dict(USA=(39, -98), CAN=(58, -100), RUS=(58, 62), CHL=(-32, -71), KIR=(2, 173), FSM=(7, 152), FJI=(-18, 178), TON=(-20, 186), WSM=(-13, 188), TUV=(-8, 179))
pos = {}
def place(ids, sx, sy, ox, oy, nx, ny, wcomp=.05):
    ll = np.array([[(fixll.get(c['cca3']) or c['latlng'])[1] * sx, -(fixll.get(c['cca3']) or c['latlng'])[0] * sy] for c in ids], float)
    for it in range(60):                                   # 先互相推开
        for i in range(len(ll)):
            dv = ll[i] - ll; ds = np.hypot(*dv.T); m = (ds > 0) & (ds < 1.05); ll[i] += (dv[m] / ds[m][:, None] * (1.05 - ds[m])[:, None] * .3).sum(0) if m.any() else 0
    ll -= ll.mean(0); g = np.array([[x - (nx - 1) / 2, y - (ny - 1) / 2] for y in range(ny) for x in range(nx)])
    cost = ((ll[:, None] - g[None]) ** 2).sum(-1) + wcomp * (g ** 2).sum(-1)[None]; a, b = linear_sum_assignment(cost)
    for i, j in zip(a, b): pos[ids[i]['cca3']] = (float(g[j][0] + ox), float(g[j][1] + oy))
grp = defaultdict(list)
for c in CT: grp[area(c)].append(c)
place(grp['美洲'], .085, .115, 4, 8.5, 8, 14, .03); place(grp['欧洲'], .16, .27, 13.5, 3.5, 9, 9, .05); place(grp['非洲'], .105, .115, 13.5, 13, 9, 12, .05); place(grp['亚洲'], .085, .13, 23, 6, 12, 10, .05); place(grp['大洋洲'], .06, .11, 29, 15, 6, 6, .05)
mnx, mny = min(p[0] for p in pos.values()), min(p[1] for p in pos.values())
ctr = [[c['cca3'], name[c['cca3']], area(c), round(pos[c['cca3']][0] - mnx, 2), round(pos[c['cca3']][1] - mny, 2)] for c in CT]
out = dict(c=ctr, r=[dict(id=r['id'], t=r['t'], kind=r['kind'], y0=r['y0'], x=r['x'], why=r['why'], src=r['src'], d=r['d'], na=sorted(r['na']), out=r.get('out', {})) for r in RULES])
(R / 'assets/d-tongxing.js').write_text('window.TX=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
with open(R / 'data/tongxing.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['国家', '洲'] + [r['t'] for r in RULES])
    for c in ctr: w.writerow([c[1], c[2]] + [r['d'].get(c[0], '无数据' if c[0] in r['na'] else '') for r in RULES])
print(len(ctr), '国')
for r in RULES:
    y = sorted(r['d'].values()); n = len(y); h = next((v for i, v in enumerate(y) if i + 1 >= 98), None); print(r['t'], n, '首', y[0], '第10国', y[9], '第50国', y[49] if n > 49 else None, '过半(98)', h, '中国', r['d'].get('CHN'), '美国', r['d'].get('USA'), '末', y[-3:])
g = {}
for c in ctr: g[c[3], c[4]] = c[1][:2]
X = sorted({a for a, b in g}); Y = sorted({b for a, b in g})
for yv in Y: print(''.join((g.get((x, yv), '　　') + '　' * 2)[:2] for x in X))
