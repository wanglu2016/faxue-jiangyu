#!/usr/bin/env python3
"""把 896 丘田排成一张鱼鳞图：先定河与两岸，再划圩，最后在圩里一刀一刀切成田。面积严格按大小分。

输出 data/layout.json：每丘田的多边形（弯曲以前的直线形）、字的位置、四至。
弯曲用一串剪切变换，网页里照同样的公式再算一遍；剪切不改变面积。
"""
import json, math, random
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import split as shp_split
from shapely import affinity, prepared

R = Path(__file__).resolve().parent.parent
d = json.load(open(R / 'data/cities.json')); C, WEI = d['C'], d['wei']
random.seed(7); rng = np.random.default_rng(7)
K = 480.0                                     # 每单位大小占多少面积
GAP = 9.0                                     # 圩与圩之间的水
A = [sum(c['a'] for c in C if c['w'] == w) for w in range(len(WEI))]

def river(x):                                 # 河心
    return 560 + 26 * math.sin((x - 300) / 210) - 10 * math.sin((x - 300) / 90)
def half(x):                                  # 半宽，越往东越宽
    t = max(0, min(1, (x - 362) / 740)); return 11 + 13 * t + 34 * max(0, t - .7) ** 1.4 / .3 ** 1.4

def solve(f, lo, hi, target):                 # f 单调，二分
    for _ in range(60):
        m = (lo + hi) / 2
        if (f(m).area < target) == (f(hi).area > f(lo).area): lo = m
        else: hi = m
    return f((lo + hi) / 2)

X0, X1 = 404, 1118
xs = np.linspace(X0, X1, 60)
def north(top):
    up = [(x, top + 26 * math.sin(x / 170 + 1) + 14 * math.sin(x / 61)) for x in xs]
    dn = [(x, river(x) - half(x)) for x in xs]
    r = [(X1 + 34 * math.sin(math.pi * k / 8), up[-1][1] + (dn[-1][1] - up[-1][1]) * k / 8) for k in range(1, 8)]
    return Polygon(up + r + dn[::-1])
def south(bot):
    dn = [(x, bot + 24 * math.sin(x / 190 + 2.4) + 13 * math.sin(x / 57)) for x in xs]
    up = [(x, river(x) + half(x)) for x in xs]
    r = [(X1 + 30 * math.sin(math.pi * k / 8), up[-1][1] + (dn[-1][1] - up[-1][1]) * k / 8) for k in range(1, 8)]
    return Polygon(up + r + dn[::-1])
def west(left):
    r = [(X0 - 20 - 9 * math.sin(y / 70), y) for y in np.linspace(276, 1016, 40)]
    l = [(left + 40 * ((y - 646) / 370) ** 2 + 16 * math.sin(y / 66), y) for y in np.linspace(276, 1016, 40)]
    return Polygon(l + r[::-1])
bank = lambda b: [i for i, w in enumerate(WEI) if w['bank'] == b]
fat = 1.075                                   # 水道占掉的
N = solve(north, -900, 500, K * sum(A[i] for i in bank('公')) * fat)
S = solve(south, 620, 2200, K * sum(A[i] for i in bank('私')) * fat)
W = solve(west, -900, X0 - 40, K * sum(A[i] for i in bank('源')) * fat)
print('北', [round(v) for v in N.bounds], '南', [round(v) for v in S.bounds], '西', [round(v) for v in W.bounds])

def halfplane(poly, a, b, c):                 # 留下 a·x+b·y<=c 的一半
    L = 4000; n = math.hypot(a, b); a, b, c = a / n, b / n, c / n
    p = (a * c, b * c); t = (-b, a)
    q = Polygon([(p[0] + t[0] * L, p[1] + t[1] * L), (p[0] - t[0] * L, p[1] - t[1] * L),
                 (p[0] - t[0] * L - a * L, p[1] - t[1] * L - b * L), (p[0] + t[0] * L - a * L, p[1] + t[1] * L - b * L)])
    return poly.intersection(q)
def power(poly, sites, target, it=420):
    P = np.array(sites, float); w = np.zeros(len(P)); target = np.array(target) / sum(target) * poly.area
    for k in range(it):
        cells = []
        for i in range(len(P)):
            g = poly
            for j in range(len(P)):
                if i != j and not g.is_empty:
                    a, b = 2 * (P[j] - P[i]); c = P[j] @ P[j] - P[i] @ P[i] + w[i] - w[j]
                    g = halfplane(g, a, b, c)
            if g.geom_type != 'Polygon': g = max(getattr(g, 'geoms', [Point(P[i]).buffer(1)]), key=lambda q: q.area)
            cells.append(g)
        ar = np.array([g.area for g in cells]); w += (target - ar) * (.55 if k > 260 else .3)
        if k < 230:
            for i, g in enumerate(cells): P[i] += (np.array(g.centroid.coords[0]) - P[i]) * .35
    print('  划圩误差', round(float(np.abs(ar / target - 1).max()), 4)); return cells

cells = {}
nb, sb, wb = N.bounds, S.bounds, W.bounds
def put(b, poly, pos):
    x0, y0, x1, y1 = poly.bounds; ids = bank(b)
    for i, g in zip(ids, power(poly, [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) for u, v in pos], [A[i] for i in ids])): cells[i] = g
#        国          政          审         察          盗          刑          言         等          税
put('公', N, [(.12, .7), (.14, .22), (.38, .7), (.36, .22), (.6, .24), (.62, .7), (.85, .2), (.84, .55), (.93, .85)])
#        亩         约           伤          睦         资          市          巧          劳         墙
put('私', S, [(.12, .3), (.36, .3), (.38, .78), (.12, .78), (.6, .3), (.85, .25), (.84, .75), (.61, .78), (.95, .5)])
put('源', W, [(.5, .5), (.5, .3), (.5, .72), (.5, .1), (.5, .92)])

def isle(cx, cy, area, seed, ax=1.0):         # 海上的岛
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]; pts = []
    for k in range(48):
        t = k / 48 * 2 * math.pi; rr = 1 + .07 * math.sin(2 * t + ph[0]) + .06 * math.sin(3 * t + ph[1]) + .03 * math.sin(5 * t + ph[2])
        c, s = math.cos(t), math.sin(t); m = (abs(c) ** 2.7 + abs(s) ** 2.7) ** (-1 / 2.7)
        pts.append((rr * m * c * ax, rr * m * s / ax))
    p = Polygon(pts); f = math.sqrt(area / p.area); return affinity.translate(affinity.scale(p, f, f, origin=(0, 0)), cx, cy)
sea = {24: (1258, 262, .95), 25: (1440, 322, .92), 26: (1430, 588, .95), 27: (1254, 838, 1.0), 28: (1430, 868, .92), 29: (1244, 566, 1.05)}
for no, (x, y, ax) in sea.items(): cells[no - 1] = isle(x, y, K * A[no - 1] * 1.05, no, ax)

# 圩：缩进去让出水面，角磨圆，再把面积调准
WP = []
for i in range(len(WEI)):
    g = cells[i]; t = K * A[i]; sea_ = WEI[i]['bank'] == '海'
    lo, hi = -6, 40
    for _ in range(40):
        m = (lo + hi) / 2; q = g.buffer(-m - 9).buffer(9)
        if q.area > t: lo = m
        else: hi = m
    q = g.buffer(-lo - 9).buffer(9)
    if q.geom_type != 'Polygon': q = max(q.geoms, key=lambda v: v.area)
    WP.append(q); print(WEI[i]['zi'], round(lo, 1), round(q.area / t, 3), end=' | ')
print()

def mrr(poly):
    r = poly.minimum_rotated_rectangle; c = list(r.exterior.coords)
    e = [(math.dist(c[k], c[k + 1]), c[k], c[k + 1]) for k in range(2)]
    e.sort(key=lambda v: -v[0]); L, p, q = e[0]; return L, e[1][0], math.atan2(q[1] - p[1], q[0] - p[0])
def cut(poly, ang, frac):                     # 垂直于 ang 方向切一刀，左边占 frac
    ux, uy = math.cos(ang), math.sin(ang); pr = [x * ux + y * uy for x, y in poly.exterior.coords]
    lo, hi = min(pr), max(pr); goal = poly.area * frac
    for _ in range(46):
        m = (lo + hi) / 2
        if halfplane(poly, ux, uy, m).area < goal: lo = m
        else: hi = m
    a, b = halfplane(poly, ux, uy, m), halfplane(poly, -ux, -uy, -m)
    f = lambda g: g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda v: v.area)
    return f(a), f(b)
leaf = {}
def carve(poly, items, flow, depth=0):
    if len(items) == 1: leaf[items[0]['id']] = poly; return
    L, B, ang = mrr(poly); tot = sum(c['a'] for c in items)
    if len(items) <= 3 and L / len(items) > B * .42: n = len(items)          # 末了几块切成长条
    else: n = 2
    ang += random.gauss(0, .09)
    if math.cos(ang) * flow[0] + math.sin(ang) * flow[1] < 0: ang += math.pi # 老的在上游
    if n == 2:
        s, k = 0, 0
        while k < len(items) - 1 and abs(s + items[k]['a'] - tot / 2) <= abs(s - tot / 2): s += items[k]['a']; k += 1
        k = max(1, k); s = sum(c['a'] for c in items[:k])
        a, b = cut(poly, ang, s / tot); carve(a, items[:k], flow, depth + 1); carve(b, items[k:], flow, depth + 1)
    else:
        s = items[0]['a']; a, b = cut(poly, ang, s / tot); leaf[items[0]['id']] = a; carve(b, items[1:], (math.cos(ang), math.sin(ang)), depth + 1)
for i in range(len(WEI)):
    b = WEI[i]['bank']; flow = {'公': (.8, -.6), '私': (.8, .6), '源': (.35, .94 if WP[i].centroid.y > 646 else -.94), '海': (.9, .43)}[b]
    best = None
    items = sorted((c for c in C if c['w'] == i), key=lambda c: c['y'])
    for tr in range(60):                      # 多切几次，挑最不尖的
        random.seed(i * 1000 + tr); leaf = {}
        carve(WP[i], items, flow)
        q = sum(max(0, .52 - 4 * math.pi * g.area / g.length ** 2) ** 2 * g.area for g in leaf.values())
        if best is None or q < best[0]: best = (q, leaf)
    for c in items: c['poly'] = best[1][c['id']]
print('切田最大误差', max(abs(c['poly'].area / (K * c['a'] * WP[c['w']].area / (K * A[c['w']])) - 1) for c in C))

# 弯曲：几层剪切
SH = [('x', 5.5, 118, .4), ('y', 5.0, 137, 1.7), ('x', 2.6, 47, 2.2), ('y', 2.4, 53, .3), ('x', 1.0, 21, .9), ('y', 1.0, 23, 2.6)]
def warp(x, y):
    for ax, amp, lam, ph in SH:
        if ax == 'x': x = x + amp * math.sin(y / lam * 2 * math.pi / 2 + ph)
        else: y = y + amp * math.sin(x / lam * 2 * math.pi / 2 + ph)
    return x, y
def dense(poly, st=5):
    o = []; cs = list(poly.exterior.coords)
    for (x0, y0), (x1, y1) in zip(cs, cs[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / st)); o += [warp(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return Polygon(o)
for c in C: c['wp'] = dense(c['poly'])
ww = [dense(p) for p in WP]

# 字放在哪里：横排 1–3 行，竖排 1–2 列，挑字最大的
import re
HAN = re.compile(r'^[\u4e00-\u9fff]+$')
def lines(s, n):
    if n == 1: return [s]
    m = re.split(r'(?<=[，。、：])', s)
    if len(m) == n and all(m): return [q.rstrip('，') for q in m]
    k = math.ceil(len(s) / n); o = [s[i * k:(i + 1) * k] for i in range(n)]
    for i in range(1, n):
        while o[i] and o[i][0] in '，。、》”」）？！：': o[i - 1] += o[i][0]; o[i] = o[i][1:]
    return [q.rstrip('，') for q in o if q]
wid = lambda s: sum(.55 if ord(ch) < 128 else 1 for ch in s)
def fit(poly, w, h):                          # 能放下 w:h 的最大矩形，返回比例与中心
    pp = prepared.prep(poly.buffer(-1.2)); x0, y0, x1, y1 = poly.bounds; best = (0, 0, 0)
    for u in np.linspace(.15, .85, 15):
        for v in np.linspace(.15, .85, 15):
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            if not pp.contains(Point(cx, cy)): continue
            lo, hi = best[0], 26
            f = lambda k: pp.contains(box(cx - w * k / 2, cy - h * k / 2, cx + w * k / 2, cy + h * k / 2))
            if not f(lo + .15): continue
            while hi - lo > .12:
                m = (lo + hi) / 2
                if f(m): lo = m
                else: hi = m
            best = (lo, cx, cy)
    return best
for c in C:
    best = (0,)
    for n in (1, 2, 3):
        if n > len(c['n']): continue
        L = lines(c['n'], n); m = max(map(wid, L)); r = fit(c['wp'], m, len(L) * 1.14)
        if r[0] > best[0] * 1.04: best = (*r, 0, L)
    if HAN.match(c['n']):
        for n in (1, 2):
            if n == 2 and len(c['n']) < 5: continue
            L = lines(c['n'], n); m = max(map(len, L)); r = fit(c['wp'], len(L) * 1.18, m * 1.04)
            if r[0] > best[0] * 1.12: best = (*r, 1, L)
    c['lab'] = [round(best[0], 2), round(best[1], 1), round(best[2], 1), best[3], best[4]]

# 四至
from shapely.strtree import STRtree
T = STRtree([c['poly'] for c in C]); riverpoly = Polygon([(x, river(x) - half(x)) for x in np.linspace(362, X1, 90)] + [(x, river(x) + half(x)) for x in np.linspace(X1, 362, 90)]).buffer(6)
for c in C:
    p = c['poly']; cx, cy = p.representative_point().coords[0] if not p.contains(p.centroid) else p.centroid.coords[0]; c['zhi'] = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ray = LineString([(cx, cy), (cx + dx * 400, cy + dy * 400)]); ex = ray.intersection(p)
        e = max((q for g in getattr(ex, 'geoms', [ex]) for q in g.coords), key=lambda q: (q[0] - cx) * dx + (q[1] - cy) * dy)
        q = Point(e[0] + dx * 1.2, e[1] + dy * 1.2); hit = [C[k] for k in T.query(q) if C[k]['poly'].contains(q) and C[k] is not c]
        if hit: c['zhi'].append(hit[0]['id'])
        else:
            far = Point(e[0] + dx * 14, e[1] + dy * 14)
            c['zhi'].append('~河' if riverpoly.contains(far) or riverpoly.contains(q) else '~海' if WEI[c['w']]['bank'] == '海' or far.x > X1 + 20 else '~港' if any(WP[k].buffer(3).contains(Point(e[0] + dx * 24, e[1] + dy * 24)) for k in range(len(WP))) else '~山' if WEI[c['w']]['bank'] == '源' else '~野')
r1 = lambda v: round(v, 1)
xy = [p for g in ww for p in g.exterior.coords]; bb = [min(p[0] for p in xy), min(p[1] for p in xy), max(p[0] for p in xy), max(p[1] for p in xy)]
simp = lambda g, t=.25: [r1(v) for q in g.simplify(t).exterior.coords[:-1] for v in q]
def big(g):                                   # 圩名放哪里
    k = fit(g, 1, 1); return [r1(k[1]), r1(k[2])]
rv = [[r1(x), r1(river(x)), r1(half(x))] for x in np.linspace(330, X1 + 40, 60)]
json.dump(dict(bb=[r1(v) for v in bb], sh=SH, wei=[dict(p=simp(p), c=[r1(v) for v in warp(*p.centroid.coords[0])]) for p in WP], river=rv,
               p={c['id']: simp(c['poly'], .05) for c in C}, lab={c['id']: c['lab'] for c in C}, zhi={c['id']: c['zhi'] for c in C}),
          open(R / 'data/layout.json', 'w'), ensure_ascii=False, separators=(',', ':'))
fs = sorted(c['lab'][0] for c in C); print('全图', [round(v) for v in bb], '字号 min/中位/max', fs[0], fs[len(fs) // 2], fs[-1], '竖排', sum(c['lab'][3] for c in C))
# 草图
import cairocffi as cairo
Wd = 1500; z = Wd / (bb[2] - bb[0] + 80); Ht = int((bb[3] - bb[1] + 80) * z); sf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Ht); g = cairo.Context(sf)
g.set_source_rgb(.86, .9, .91); g.paint(); g.scale(z, z); g.translate(40 - bb[0], 40 - bb[1])
COL = dict(古=(.79, .68, .5), 罗=(.55, .66, .45), 普=(.9, .74, .38), 中=(.83, .5, .42), 教=(.36, .58, .55), 国=(.52, .55, .74), 他=(.72, .55, .68))
g.select_font_face('Noto Sans CJK SC')
for c in C:
    q = list(c['wp'].exterior.coords); g.move_to(*q[0]); [g.line_to(*p) for p in q[1:]]; g.set_source_rgb(*COL[c['xi']]); g.fill_preserve(); g.set_source_rgb(.2, .2, .2); g.set_line_width(.8); g.stroke()
sf.write_to_png('/tmp/layout.png')
