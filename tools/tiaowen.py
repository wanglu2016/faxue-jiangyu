#!/usr/bin/env python3
"""把现行有效的法律全文切成一条一条，数字数、分类、找出法律之间的引用。
用法：python3 tools/tiaowen.py <whthomas/china-laws 的本地目录>
输出 assets/d-tiaowen.js（目录与分类）、assets/d-tiaowen-text.js（全文，deflate 压缩）、data/falv.csv
"""
import base64, collections, csv, json, re, sys, zlib
from pathlib import Path
R = Path(__file__).resolve().parent.parent; SRC = Path(sys.argv[1]) / 'markdown'
N = '零〇一二三四五六七八九十百千'
ART = re.compile(rf'^[\s　]*(第[{N}]+条(?:之[{N}]+)?)(?:[　\s]+(.*)|)$'); HEAD = re.compile(rf'^[\s　]*(第[{N}]+[编章节分])[　\s]+(\S.*)$')
DEPT = ['宪法相关', '民商', '行政', '经济', '社会', '刑事', '诉讼与非诉讼', '生态环境']
def dept(t):
    s = t.replace('中华人民共和国', '')
    J = lambda *w: any(x in s for x in w); E = lambda *w: s in w
    if J('诉讼', '仲裁', '调解法', '引渡', '公证法', '刑事司法协助'): return 6
    if E('刑法') or J('反有组织犯罪', '反电信网络诈骗', '惩治骗购', '反跨境腐败'): return 5
    if J('生态环境法典', '长江', '黄河', '青藏', '湿地', '黑土地', '国家公园', '野生动物', '防沙', '森林法', '草原法', '水土保持', '节约能源', '循环经济', '可再生', '海岛保护', '核安全'): return 7
    if J('集体经济组织'): return 1
    if J('宪法', '选举', '代表大会', '代表法', '组织法', '立法法', '特别行政区', '国旗', '国徽', '国歌', '国籍', '勋章', '戒严', '国家赔偿', '国防法', '国家安全', '反分裂', '领海', '专属经济区', '缔结条约', '特权与豁免', '集会', '民族区域', '民族团结', '监察', '英雄烈士', '法官法', '检察官法', '国界', '对外关系', '国家豁免', '财产司法强制', '反外国制裁', '驻外', '人民陪审员', '户口', '居民身份证', '预备役', '军官', '兵役', '警衔'): return 0
    if J('民法典', '公司法', '合伙', '独资', '证券', '保险法', '票据', '信托', '商标', '专利', '著作权', '海商', '破产', '商业银行', '外商投资', '台湾同胞投资', '招标', '拍卖', '涉外民事', '农民专业合作', '期货', '农村土地承包法', '消费者权益', '电子签名', '电子商务', '集体经济组织', '城市房地产'): return 1 if '社会保险' not in s and '军人保险' not in s else 4
    if J('劳动', '工会', '未成年人', '老年人', '残疾人', '妇女', '社会保险', '军人保险', '慈善', '公益事业', '红十字', '安全生产', '职业病', '矿山安全', '就业', '社会救助', '家庭暴力', '家庭教育', '归侨', '退役军人', '军人地位', '境外非政府', '法律援助', '无障碍', '探亲', '退休', '离职休养'): return 4
    if J('税', '预算', '审计', '统计', '会计', '价格', '反垄断', '不正当竞争', '中国人民银行', '银行业监督', '反洗钱', '农业', '种子', '畜牧', '渔业', '土地管理', '矿产', '煤炭', '电力', '能源法', '水法', '铁路', '公路', '民用航空', '港口', '航道', '邮政', '烟草', '计量', '标准化', '产品质量', '广告', '对外贸易', '出口管制', '商品检验', '动植物检疫', '动物防疫', '政府采购', '国有资产', '中小企业', '民营经济', '乡村振兴', '旅游', '资产评估', '粮食', '农产品', '深海', '海域使用', '自由贸易港', '石油', '建筑法', '个人信息', '数据安全', '网络安全', '循环', '发展规划', '反食品浪费', '特区', '耕地'): return 3
    return 2
def typ(s):
    if re.search(r'罚款|有期徒刑|拘役|无期徒刑|死刑|吊销|没收违法|没收财产|警告|处分|追究(刑事|法律|其)|依法追究|责令改正|(?<!不)承担(民事|侵权|违约|赔偿|法律|连带|刑事)|行政拘留|予以拘留|赔偿损失', s): return 0
    if re.search(r'不得|禁止|严禁|不准', s): return 1
    if re.search(r'应当|必须|应(?=由|依|向|于)|负有|有义务', s): return 2
    if re.search(r'可以|有权|享有|鼓励|支持|自愿|自由', s): return 3
    return 4
laws = []
for f in sorted((SRC / '法律').glob('*.md')) + sorted((SRC / '宪法').glob('*2018年修正文本*.md')):
    s = f.read_text(); m = lambda k: (re.search(rf'^{k}: "(.*)"', s, re.M) or [0, ''])[1]
    if m('status') != '有效' or not s: continue
    body = s.split('---', 2)[2].replace('\r', ''); L = []
    for l in body.split('\n'):                       # 把被硬折断的行接回去
        l = l.replace('*', '').rstrip()
        if l.startswith(('#', '>', '|')): l = l.lstrip('#> ')
        if not l.strip(): continue
        if L and not l.startswith(('　', ' ', '第', '（', '(', '附')) and not re.search(r'[。：；！？”)）]$', L[-1]) and len(L[-1]) > 14 and ART.match(L[-1]) is not None or (L and len(L[-1]) > 18 and re.search(r'[\u4e00-\u9fff、，]$', L[-1]) and not HEAD.match(l) and not ART.match(l) and not l.startswith(('　', '（', '附'))): L[-1] += l.strip()
        else: L.append(l)
    arts, heads, cur = [], [], None; h = []
    cutoff = False
    for l in L:
        if arts and re.match(r'^[\s　]*(附件|附表|附录|个人所得税税率表|附[：:]|附$|注[：:])', l) or l.lstrip(' 　').startswith(('+-', '+=', '|')): cur = None; cutoff = cutoff or bool(arts); continue
        if cutoff and not ART.match(l) and not HEAD.match(l): continue
        a = ART.match(l)
        if a: cur = [a[1], [(a[2] or '').strip()], list(h)]; arts.append(cur); h = []; continue
        g = HEAD.match(l)
        if g:
            if arts or True: h = [x for x in h if '编分章节'.index(x[0][-1]) < '编分章节'.index(g[1][-1])] + [(g[1], re.sub(r'[\s　]+', '', g[2]))]; cur = None
            continue
        if cur is not None: cur[1].append(l.strip(' 　'))
    # 目录里也有章名，会在正文前累积；只留最后一轮
    if len(arts) < 4: print('略去', m('title'), len(arts)); continue
    if arts[0][2]:
        q = arts[0][2]; seen = {}
        for x in q: seen[x[0][-1]] = x
        arts[0][2] = [seen[k] for k in '编分章节' if k in seen and (k != '节' or '章' not in seen or True)]
    t = re.sub(r'（\d{4}(年修正文本)?）', '', m('title')); t = re.sub(r'（2018年修正文本）', '', t)
    laws.append(dict(t=t, d=dept(t), pub=m('publish')[:10], eff=m('effective_date')[:10], a=[[n, '\n'.join(x for x in p if x), hh] for n, p, hh in arts], url=m('url')))
short = lambda t: t.replace('中华人民共和国', '')
laws.sort(key=lambda l: (l['d'], -sum(len(a[1]) for a in l['a'])))
laws.sort(key=lambda l: l['d']); ix = {l['t']: i for i, l in enumerate(laws)}
cite = collections.Counter()
for i, l in enumerate(laws):
    for a in l['a']:
        for q in set(re.findall(r'《(中华人民共和国[^《》]{1,30}?)》', a[1])):
            if q in ix and ix[q] != i: cite[i, ix[q]] += 1
    whole = '\n'.join(a[1] for a in l['a']); l['w'] = [len(re.findall(p, whole)) for p in ('应当', '可以', '不得', '禁止', '有权', '罚款')]
txt = '\x02'.join('\x01'.join(a[1] for a in l['a']) for l in laws); zz = zlib.compressobj(9, zlib.DEFLATED, -15); z = zz.compress(txt.encode()) + zz.flush()
hd = lambda h: ' '.join(x[0] + ' ' + x[1] for x in h)
out = dict(dept=DEPT, laws=[dict(t=short(l['t']) if l['t'].startswith('中华') else l['t'], d=l['d'], p=l['pub'], e=l['eff'], w=l['w'], n=[len(a[1]) for a in l['a']], k=''.join(str(typ(a[1])) for a in l['a']),
           h=[[i, hd(a[2])] for i, a in enumerate(l['a']) if a[2]], x=[[i, a[0]] for i, a in enumerate(l['a']) if '之' in a[0]]) for l in laws], cite=[[a, b, n] for (a, b), n in sorted(cite.items())])
(R / 'assets').mkdir(exist_ok=True)
(R / 'assets/d-tiaowen.js').write_text('window.TW=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
(R / 'assets/d-tiaowen-text.js').write_text('window.TWZ="' + base64.b64encode(z).decode() + '";')
with open(R / 'data/falv.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow('法律 部门 公布或修改 施行 条数 字数 应当 可以 不得 禁止 有权 罚款 罚则条 禁止条 义务条 许可条 其他条 引用他法 被引用'.split())
    ou, inn = collections.Counter(), collections.Counter()
    for (a, b), n in cite.items(): ou[a] += 1; inn[b] += 1
    for i, l in enumerate(laws):
        k = collections.Counter(typ(a[1]) for a in l['a']); w.writerow([l['t'], DEPT[l['d']], l['pub'], l['eff'], len(l['a']), sum(len(a[1]) for a in l['a']), *l['w'], *[k[j] for j in range(5)], ou[i], inn[i]])
json.dump([[l['t'], [a[1] for a in l['a']], l['pub'], l['d']] for l in laws], open('/tmp/laws.json', 'w'), ensure_ascii=False)
tot = sum(len(a[1]) for l in laws for a in l['a']); print(len(laws), '部', sum(len(l['a']) for l in laws), '条', tot, '字；压缩后', len(z), '；类', collections.Counter(typ(a[1]) for l in laws for a in l['a']))
for d in range(8): print(DEPT[d], [short(l['t']) for l in laws if l['d'] == d])
print('字数前十', sorted(((sum(len(a[1]) for a in l['a']), short(l['t'])) for l in laws), reverse=True)[:10]); print('被引', [(short(laws[b]['t']), n) for b, n in inn.most_common(12)]); print('字', len(set(txt)))
import statistics; print('有缺号的', [short(l['t']) for l in laws if len(l['a']) != len({a[0] for a in l['a']})])
