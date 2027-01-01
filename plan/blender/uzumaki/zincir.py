"""Uzumaki chakra zinciri: ortası boş bakla (+Y boyunca), mızrak uç (+Y'ye bakar), parşömen rulosu.  COLOR.r = ton (0 koyu hat, 1 sıcak kenar)
blender -b --python plan/blender/uzumaki/zincir.py -> godot/assets/fx_bl/uzumaki/zincir.glb"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/uzumaki'
T = lambda t, a=0.: (t, 0, 0, a)


def bakla():
    """uzun oval halka: iç kenar koyu, dış pah sıcak; boy 1, delik açık"""
    p = P(); n, m = 26, 8; V, C, F = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a); s = lambda v, e: math.copysign(abs(v) ** e, v)
        k = np.array((.215 * s(ca, .80), .385 * s(sa, .72), 0)); nr = np.array((ca * 1.25, sa * .8, 0)); nr /= np.linalg.norm(nr); r = .078 * (1 + .16 * abs(sa) ** 3)
        for j in range(m):
            b = 2 * math.pi * (j + .5) / m; q = k + nr * math.cos(b) * r * 1.05 + np.array((0, 0, 1)) * math.sin(b) * r * .92; V.append(q); C.append(T(.08 if math.cos(b) < -.5 else (.42 if math.cos(b) < .3 else .95)))
    for i in range(n):
        for j in range(m): a, b, c, d = i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j; F.append((a, d, c, b))
    p.ek(V, F, C); return p


def uc():
    """sivri uç: dört yüzlü mızrak, iki geri kanca; köken arkada, uç +Y"""
    p = P(); V, C, F = [], [], []; H_ = [(0, .05, .4), (.10, .07, .3), (.26, .17, .9), (.42, .13, .6), (.95, .004, 1.)]
    for y, r, t in H_:
        for k in range(8): a = math.pi / 4 * k; q = r * (1 if k % 2 == 0 else .55); V.append((math.cos(a) * q, y, math.sin(a) * q * .62)); C.append(T(t if k % 2 == 0 else t * .35))
    for j in range(len(H_) - 1):
        for k in range(8): a, b = j * 8 + k, j * 8 + (k + 1) % 8; F.append((a, a + 8, b + 8, b))
    F.append(tuple(range(8))); F.append(tuple(reversed(range(32, 40)))); p.ek(V, F, C)
    for sx in (-1, 1): q = P(); tup(q, [(sx * .14, .27, 0), (sx * .24, .16, 0), (sx * .27, -.02, 0)], [.045, .035, .004], (1, 1, 1), 1, 6); p.ek(q.v, q.f, [T(.85)] * len(q.v))
    return p


def rulo():
    """parşömen rulosu: dikey, boy 1; alfa: 0 kâğıt, 1 ahşap topuz"""
    p = P(); q = P(); dolu(q, [(.02, .43, (.5,) * 3), (.085, .43, (.95,) * 3), (.095, .41, (.95,) * 3), (.095, -.41, (.72,) * 3), (.085, -.43, (.6,) * 3), (.02, -.43, (.4,) * 3)], 16, (1, 1, 1)); p.ek(q.v, q.f, [T(c[0]) for c in q.c])
    for s in (1, -1): q = P(); dolu(q, [(.01, .56, (.9,) * 3), (.05, .55, (.9,) * 3), (.062, .52, (.6,) * 3), (.045, .48, (.25,) * 3), (.055, .42, (.5,) * 3)], 14, (1, 1, 1)); p.ek(np.array(q.v) * (1, s, 1), q.f if s > 0 else [tuple(reversed(f)) for f in q.f], [T(c[0], 1.) for c in q.c])
    return p


temiz(); nesne('bakla', bakla(), aci=50); nesne('uc', uc(), aci=25); nesne('rulo', rulo(), aci=50); yaz('zincir')
