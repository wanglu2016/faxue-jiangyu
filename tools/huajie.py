#!/usr/bin/env python3
"""公园里禁止车辆入内：三十二样东西，离“汽车”越远放得越靠边，每样一块一样大的地。写出 assets/d-huajie.js"""
import json, math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, LineString
R = Path(__file__).resolve().parent.parent
PR = [('lun', '有轮子'), ('dong', '自己有动力'), ('zai', '载着人'), ('zhong', '比人重得多'), ('di', '在园里的地上走'), ('kuai', '跑得比人快'), ('ren', '靠人力推拉蹬'), ('gong', '在办公事'), ('zhu', '替人代步'), ('wan', '是玩具或摆设')]
IT = [
 ('私家车', 'lun dong zai zhong di kuai', '周末带孩子来玩，想把车开到草地边上。', '汽车'),
 ('电动自行车', 'lun dong zai di kuai', '没有声音，二十五公里一小时。', ''),
 ('自行车', 'lun zai di kuai ren', '骑得不快，也不慢。', ''),
 ('停着的共享单车', 'lun ren', '靠在门里的树上，没有人骑。', ''),
 ('电动滑板车', 'lun dong zai di kuai', '站在上面走，脚不沾地。', ''),
 ('滑板', 'lun zai di kuai ren', '几个少年在台阶上练跳。', ''),
 ('旱冰鞋', 'lun zai di kuai ren', '穿在脚上。算鞋，还是算车？', ''),
 ('婴儿车', 'lun zai di ren zhu', '孩子睡着了。', ''),
 ('轮椅', 'lun zai di ren zhu', '老伴推着。', ''),
 ('电动轮椅', 'lun dong zai di zhu', '自己开，走得和人一样快。', ''),
 ('老头乐', 'lun dong zai zhong di kuai zhu', '有顶有门的四轮代步车，开它的人七十五岁，腿不好。', ''),
 ('救护车', 'lun dong zai zhong di kuai gong', '湖边有人倒下了。', ''),
 ('追小偷的警车', 'lun dong zai zhong di kuai gong', '小偷跑进了树林。', ''),
 ('公园的洒水车', 'lun dong zai zhong di gong', '每天早上六点来，公园自己的。', ''),
 ('园丁的手推车', 'lun di ren gong', '一个轮子，装着树叶。', ''),
 ('冰淇淋车', 'lun dong zai zhong di', '放着音乐，慢慢开，后面跟着一群孩子。', ''),
 ('小孩开的玩具车', 'lun dong zai di wan', '电瓶的，坐进去能开，爸爸在旁边走。', ''),
 ('遥控赛车', 'lun dong di kuai wan', '巴掌大，声音很响。', ''),
 ('当纪念碑的坦克', 'zhong wan', '立在草坪中央，打过仗，发动机早就拆了。', '富勒1958年拿一辆军用卡车问过哈特。'),
 ('骑马', 'zai zhong di kuai', '没有轮子，会留下马粪。', ''),
 ('马车', 'lun zai zhong di kuai', '拉着一对新人来拍照。', ''),
 ('狗拉雪橇', 'zai di kuai', '下了大雪，六条狗。', ''),
 ('买菜的小拉车', 'lun di ren', '两个轮子，装着白菜。', ''),
 ('旅行箱', 'lun di ren', '刚下火车，顺路进来看看。', ''),
 ('能骑的旅行箱', 'lun dong zai di', '电动的，坐上去就走。', ''),
 ('无人机', 'dong kuai', '在头顶上嗡嗡响。', ''),
 ('飞过的客机', 'lun dong zai zhong kuai', '在一万米高的天上，不过确实在公园上方。', ''),
 ('落下来的热气球', 'zai zhong', '风向变了，不得不落。', ''),
 ('湖上的小船', 'zai ren', '公园自己出租的。', ''),
 ('地下的地铁', 'lun dong zai zhong kuai', '从草坪下面二十米穿过去。', ''),
 ('送外卖的机器人', 'lun dong di', '六个轮子，自己认路，会让人。', ''),
 ('推着走的电动车', 'lun dong di', '骑手下了车，推着穿过公园，省五分钟。', '')]
K = [k for k, _ in PR]; A = np.array([[k in t[1].split() for k in K] for t in IT], float); n = len(IT); assert n == 32
D = np.abs(A[:, None] - A[None]).sum(-1) + .35 * (np.arange(n)[:, None] != np.arange(n)[None])
J = np.eye(n) - 1 / n; B = -.5 * J @ (D ** 2) @ J; w, V = np.linalg.eigh(B); X = V[:, -2:] * np.sqrt(w[-2:])
X -= X[0]; ang = np.arctan2(X[:, 1], X[:, 0]); rk = np.argsort(np.argsort(D[0] + .01 * np.hypot(*X.T))); rad = np.sqrt(rk / n)
th = np.linspace(0, 2 * np.pi, 97)[:-1]; park = Polygon([((1.42 + .05 * math.sin(3 * t + 1) + .03 * math.sin(5 * t)) * np.sign(math.cos(t)) * abs(math.cos(t)) ** .74, (1 + .04 * math.sin(2 * t + .5) + .03 * math.sin(5 * t + 2)) * np.sign(math.sin(t)) * abs(math.sin(t)) ** .74) for t in th])
P = np.c_[rad * np.cos(ang) * 1.3, rad * np.sin(ang) * .9]; P[0] = 0; P0 = P.copy(); W = np.zeros(n); tgt = park.area / n
def half(g, a, b, c):
    m = math.hypot(a, b); a, b, c = a / m, b / m, c / m; p, t = (a * c, b * c), (-b, a); L = 20
    return g.intersection(Polygon([(p[0] + t[0] * L, p[1] + t[1] * L), (p[0] - t[0] * L, p[1] - t[1] * L), (p[0] - t[0] * L - a * L, p[1] - t[1] * L - b * L), (p[0] + t[0] * L - a * L, p[1] + t[1] * L - b * L)]))
for it in range(500):
    C = []
    for i in range(n):
        g = park
        for j in range(n):
            if i != j and not g.is_empty: a, b = 2 * (P[j] - P[i]); g = half(g, a, b, P[j] @ P[j] - P[i] @ P[i] + W[i] - W[j])
        C.append(g)
    ar = np.array([g.area for g in C]); W += (tgt - ar) * (.5 if it > 250 else .25)
    if it < 260:
        for i, g in enumerate(C):
            if not g.is_empty: P[i] += (np.array(g.centroid.coords[0]) - P[i]) * .4 + (P0[i] - P[i]) * .16
        P[0] = 0
print('面积误差', np.abs(ar / tgt - 1).max())
def dens(L):
    o = []
    for (a, b), (c, d) in zip(L, L[1:]):
        m = max(1, round(math.hypot(c - a, d - b) / .04)); o += [(a + (c - a) * k / m, b + (d - b) * k / m) for k in range(m)]
    o.append(L[-1]); return [v for x, y in o for v in (round(100 * (x + .016 * math.sin(y * 6 + 1) + .008 * math.sin(y * 15)), 2), round(100 * (y + .016 * math.sin(x * 5 + 2) + .008 * math.sin(x * 14 + 1)), 2))]
E = []
for i in range(n):
    for j in range(i + 1, n):
        s = C[i].buffer(1e-6).intersection(C[j].buffer(1e-6)); s = C[i].exterior.intersection(C[j].buffer(1e-5)) if s.length > .02 else None
        if s is None or s.is_empty: continue
        if s.geom_type != 'LineString':
            from shapely.ops import linemerge
            s = linemerge([g for g in s.geoms if g.geom_type == 'LineString']); 
            if s.geom_type != 'LineString': s = max(s.geoms, key=lambda q: q.length)
        if s.length > .015: E.append([i, j, dens(list(s.coords))])
out = dict(P=[[k, t] for k, t in PR], I=[dict(n=t[0], a=[int(v) for v in A[i]], x=t[2], z=t[3], p=dens(list(C[i].exterior.coords)), c=[round(100 * v, 1) for v in C[i].centroid.coords[0]]) for i, t in enumerate(IT)], E=E, O=dens(list(park.exterior.coords)))
(R / 'assets/d-huajie.js').write_text('window.HJ=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
print(n, '样', len(E), '条边', (R / 'assets/d-huajie.js').stat().st_size // 1000, 'KB')
