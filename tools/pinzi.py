"""汇文明朝体的字模早于类推简化，有些字还是繁体偏旁。用同一套字模里的偏旁拼出简体。
用法：python3 tools/pinzi.py <匯文明朝體.ttf> <输出.ttf>"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import Polygon, box as Box
from shapely.ops import unary_union
from shapely import affinity
f = TTFont(sys.argv[1]); cm = f.getBestCmap(); gs = f.getGlyphSet(); U = f['head'].unitsPerEm
def flat(ch):                                             # 轮廓压成折线，再做布尔运算
    p = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); R, c = [], []
    for op, a in p.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            P = list(a); s = c[-1]
            for i, q in enumerate(P[:-1]):
                e = P[-1] if i == len(P) - 2 else ((q[0] + P[i + 1][0]) / 2, (q[1] + P[i + 1][1]) / 2)
                c += [((1 - t) ** 2 * s[0] + 2 * t * (1 - t) * q[0] + t * t * e[0], (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * q[1] + t * t * e[1]) for t in (.33, .67, 1)]; s = e
            if len(P) == 1: c.append(P[0])
        elif op == 'curveTo':
            s = c[-1]; q, r, e = a
            c += [tuple((1 - t) ** 3 * s[k] + 3 * t * (1 - t) ** 2 * q[k] + 3 * t * t * (1 - t) * r[k] + t ** 3 * e[k] for k in (0, 1)) for t in (.25, .5, .75, 1)]
        elif len(c) > 2: R.append(c)
    g = Polygon()
    for q in sorted((Polygon(r).buffer(0) for r in R), key=lambda q: -q.area): g = g.symmetric_difference(q)
    return g
def cut(ch, x0, y0, x1, y1): return flat(ch).intersection(Box(x0 * U, y0 * U, x1 * U, y1 * U))
def to(g, x0, y0, x1, y1):                                # 缩放到指定的框
    a, b, c, d = g.bounds; g = affinity.scale(g, (x1 - x0) * U / (c - a), (y1 - y0) * U / (d - b), origin=(a, b)); return affinity.translate(g, x0 * U - a, y0 * U - b)
def bold(g, w): return g.buffer(w * U, join_style=2)      # 缩窄以后笔画变细，补回来
def put(ch, *gs_):
    g = unary_union(gs_).simplify(.8); pen = TTGlyphPen(None)
    for q in getattr(g, 'geoms', [g]):
        if q.area < 30: continue
        for ring, cw in [(q.exterior, True)] + [(r, False) for r in q.interiors]:
            P = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            if ring.is_ccw == cw: P = P[::-1]
            pen.moveTo(P[0]); [pen.lineTo(p) for p in P[1:]]; pen.closePath()
    n = cm[ord(ch)]; w = f['hmtx'][n][0]; k = pen.glyph(); f['glyf'][n] = k; k.recalcBounds(f['glyf']); f['hmtx'][n] = (w, k.xMin)
yan = cut('讨', 0, -.3, .385, 1)                          # 讠
jin = cut('钦', 0, -.3, .43, 1)                           # 钅
put('证', yan, to(cut('征', .37, -.3, 1, 1), .40, -.09, .97, .72))
put('论', yan, to(cut('伦', .335, -.3, 1, 1), .38, -.10, .98, .78))
put('讲', yan, to(cut('耕', .5, -.3, 1, 1), .42, -.10, .97, .77))
put('让', yan, bold(to(flat('上'), .39, -.05, .97, .77), .006))
put('认', yan, bold(to(flat('人'), .36, -.11, .99, .77), .004))
put('铁', jin, to(cut('跌', .44, -.3, 1, 1), .45, -.12, .97, .78))
put('钥', jin, to(cut('明', .47, -.3, 1, 1), .47, -.10, .92, .76))
put('辆', cut('轮', 0, -.3, .40, 1), bold(to(cut('俩', .295, -.3, 1, 1), .42, -.09, .95, .77), .007))
put('观', cut('欢', 0, -.3, .435, 1), to(cut('规', .475, -.3, 1, 1), .46, -.11, .98, .76))
put('顾', bold(to(flat('厄'), .04, -.09, .46, .76), .006), to(cut('顿', .47, -.3, 1, 1), .47, -.12, .96, .77))
put('药', cut('芍', 0, .52, 1, 1) if ord('芍') in cm else cut('艺', 0, .56, 1, 1), bold(to(flat('约'), .06, -.12, .95, .55), .005))
put('继', cut('经', 0, -.3, .385, 1), to(cut('断', 0, -.3, .50, 1), .41, -.09, .96, .75))
f.save(sys.argv[2])
