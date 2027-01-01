"""Önizleme sahneleri: zaman ve yerler oyundaki akışın aynısı (kamera adları: on, yan, uc). Hedef mankeni yalnız önizleme içindir."""
import math, numpy as np
from cek import yapan, hedef
AZ = lambda u, a, b: max(0., min(1., (u - a) / (b - a)))
guc = lambda u, g=1.4, sn=.45: g * max(0., 1 - u / sn) if u >= 0 else 0.
KAM = lambda uz=7.5, yuk=2.0, m=(0, 1.0, -1.2): dict(on=((m[0] + .9, yuk, m[2] - uz), m), yan=((m[0] + uz, yuk, m[2]), m), uc=((m[0] + uz * .66, yuk + 1.1, m[2] + uz * .74), m))


def s_raiton_nagashi():
    ID = 'raiton_nagashi'; TUT = .8; HD = [((1.1, 0, -2.6), math.pi), ((-2.3, 0, .6), -1.8)]
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []
            if .08 < t and u < 0: b = 1 + .22 * AZ(t, .3, 1.1); fx.append((ID, 'topla', t, (0, 0, 0), b * min(1, .4 + (t - .08) * 5), 0)); isik = [((0, .8, .3), .35 + .25 * AZ(t, .3, 1.1))]
            if u >= 0:
                b = 1.22; fx += [(ID, 'bosal', u, (0, 0, 0), b, 0), (ID, 'cam', 0, (0, 0, 0), b, 0, dict(yirt=0))][: 2 if u > .12 else 1]; isik = [((0, 1.0, 0), guc(u, 1.3, .5)), ((0, .4, 0), .30 * (u < 3))]
                if u > .15: fx.append((ID, 'artik', u, (0, 0, 0), b, 0, dict(yirt=AZ(u, 2.6, 3.2))))
                if u > .06: iz = [(ID, 'iz', (0, 0, 0), 8.8 * b, 0, max(0, 1 - u / 2.4), 1)]
                fx += [(ID, 'isabet', u - .05 + i * .2, p, 1, y, dict(yirt=AZ(u, 1.3, 1.6), tohum=i * .4)) for i, (p, y) in enumerate(HD)]
            return dict(govde=[g] + [hedef(C, u - .04, p, y) for p, y in HD], fx=fx, iz=iz, isik=isik, sars=max(0, 1 - u / .28) if u >= 0 else 0)
        return f
    return dict(ad='Raiton: Hōden (raiton_nagashi)', sahne=sahne, son=3.4, t0=1.1, anlar=[.12, .28, .8, 1.11, 1.15, 1.22, 1.32, 1.46, 1.6, 1.9, 2.6, 3.3], kam=dict(KAM(7.6, 2.5, (0, .8, -.3)), el=((1.9, 1.5, -3.0), (0, .85, 0))))


def hedefe(kid, C, u, p, sn, y=math.pi, son=.3): return [(kid, 'isabet', u, p, 1, y, dict(yirt=AZ(u, sn, sn + son)))] if 0 <= u < sn + son else []


KES = .35      # oyundaki toparlanma: klip bırakıştan bu kadar sonra biter, poz oyunun kendi geçişiyle bırakılır


def savrul(C, u, p, hiz=8., hop=.7, bekle=.10):
    """çarpılan geriye uçar (oyunda bunu itme değeri yapar): önce vuruşta bir an donar, sonra sırt üstü savrulup kayarak durur -> (gövde satırı, yer, dönüş)"""
    v = max(0., u - bekle); T = .46; q = min(1., v / T); yol = -hiz * .40 * (1 - (1 - q) ** 1.6) - .35 * AZ(v, T, T + .35); y = 4 * hop * q * (1 - q); a = -1.05 * math.sin(math.pi * min(1, q * 1.02)) ** .8 if 0 < q < 1 else 0.; c, s = math.cos(a), math.sin(a)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) @ np.diag([-1., 1., -1.]); b = np.array(p, float) + [0, y, yol]; o = b + [0, .9, 0] - R @ np.array([0, .9, 0]); g = hedef(C, u if u < 0 else min(u, .10) if v <= 0 else .10 + v, p); return (*g[:3], tuple(o), math.pi, R), o, R


def s_raikyu():
    ID = 'raikyu'; TUT = .8; V = 34.; HZ = -9.0
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []; k = 1 + .35 * AZ(t, .5, 1.3); s = u - .2; tc = (abs(HZ) - 1.3) / V; m = (e[0] + e[1]) / 2 if u < 0 else e[1] + np.array([0, .27, 0]); y = int(t * 15) % 12 not in (3, 8)
            if .22 < t and s < 0: fx.append((ID, 'topla', t, m, k * min(1, .4 + (t - .22) * 4), 0)); isik = [(m, .55 if y else .15)]
            if 0 <= s < tc: q = np.array([0, 1.32, -.75 - V * s]); fx.append((ID, 'ucus', s, q, 1., 0)); isik = [(q, 1.)]
            w = s - tc; p = np.array([0, 1.12, HZ + .42])
            if w >= 0: fx += [(ID, 'carp', w, p, 1., 0), (ID, 'artik', w - .10, (0, 0, HZ + .42), 1., 0, dict(yirt=AZ(w, 1.5, 2.2)))] ; isik = [(p, guc(w, 1.2, .10) + guc(w - .233, .6, .07) if w >= .233 else guc(w, 1.2, .10))]; iz = [(ID, 'iz', (0, 0, HZ + .42), 4.4, 0, max(0, 1 - w / 1.8), 1)]
            hg, ho, hR = savrul(C, w, (0, 0, HZ), 9.6)
            if w >= 0: fx += [(ID, 'patla', w - .033, (0, 0, HZ + .42), 1., 0)] + ([(ID, 'yarik', 0, (0, 0, HZ + .42), 1., 0)] if w >= .56 else []) + ([(ID, 'isabet', w - .06, ho, 1, 0, dict(R=hR, yirt=AZ(w, .8, 1.1)))] if .06 < w < 1.1 else [])
            return dict(govde=[g, hg], fx=fx, iz=iz, isik=isik, irenk=(.62, .82, 1.), sars=max(0, 1 - w / .2) * .7 if w >= 0 else 0)
        return f
    yk = lambda t: ((2.3, 1.7, -2.1), (0, 1.15, -.25)) if t < 1.515 else ((5.2, 1.8, -5.2), (0, 1.0, -5.0)) if t < 1.70 else ((3.4, 1.8, HZ + 3.0), (0, .9, HZ + .2))
    return dict(ad='Raiton: Hodoke Kaminari (raikyu)', sahne=sahne, son=3.2, t0=1.3, anlar=[.30, .75, 1.10, 1.44, 1.51, 1.60, 1.733, 1.77, 1.84, 1.94, 2.02, 2.6], buyuk=[('uc', 1.10), ('arka', 1.60), ('arka', 1.77), ('uc', 1.84), ('arka', 2.02), ('arka', 2.9)], kam=dict(arka=((1.0, 2.75, 4.4), (.1, .95, -9.0), 34), uc=yk, yan=((11.5, 2.2, -6.2), (0, 1.1, -6.2)), on=((2.4, 2.1, HZ - 5.6), (0, 1.0, -4))))


def s_raigeki():
    ID = 'raigeki'; TUT = .6; HZ = -3.05
    def sahne(C):
        def f(t):
            u0 = t - .45 - TUT; d = 1.35 * max(0, min(1, (u0 - .15) / .15)); g, u, e = yapan(C, ID, t, TUT, pos=(0, 0, -d)); fx = []; iz = []; isik = []; k = 1 + .3 * AZ(t, .45, 1.05); w = u - .30; p = np.array([.06, 1.16, -d - .82]); y = int(t * 15) % 14 not in (2, 6, 7, 11)
            if t > .1 and w < 0: a_ = .85 * (1 - AZ(u, .16, .26)); fx.append((ID, 'topla', t, e[0], k * min(1, .5 + (t - .1) * 3), 0, dict(R=np.array([[1, 0, 0], [0, math.cos(a_), math.sin(a_)], [0, -math.sin(a_), math.cos(a_)]])))); isik = [(e[0], .55 if y else .1)]
            if w >= 0: fx += [(ID, 'darbe', w, p, 1., 0), (ID, 'artik', w - .10, (0, 0, -d - .6 - 1.7), 1., 0, dict(yirt=AZ(w, 1.5, 2.2)))]; isik = [(p + [0, 0, -1.2], guc(w, 1.2, .10) + (guc(w - .183, .6, .07) if w >= .183 else 0))]; iz = [(ID, 'iz', (0, 0, -d - .6 - 1.7), 4.4, 0, max(0, 1 - w / 1.8), 1)]
            hg, ho, hR = savrul(C, w, (0, 0, HZ), 8.)
            if w >= 0: Y0 = (0, 0, -d - 2.3); fx += [(ID, 'patla', w - .033, Y0, 1., 0)] + ([(ID, 'yarik', 0, Y0, 1., 0)] if w >= .56 else []) + ([(ID, 'isabet', w - .03, ho, 1, 0, dict(R=hR, yirt=AZ(w, 1.0, 1.3)))] if .03 < w < 1.3 else [])
            return dict(govde=[g, hg], fx=fx, iz=iz, isik=isik, irenk=(.62, .82, 1.), sars=max(0, 1 - w / .22) if w >= 0 else 0)
        return f
    return dict(ad='Raiton: Tsuranuki Eda (raigeki)', sahne=sahne, son=3.0, t0=1.05, anlar=[.25, .55, .8, 1.12, 1.33, 1.355, 1.39, 1.46, 1.54, 1.62, 1.8, 2.7], buyuk=[('uc', .8), ('arka', 1.36), ('uc', 1.39), ('arka', 1.46), ('arka', 1.8), ('uc', 2.7)], kam=dict(arka=((1.35, 2.75, 3.6), (.1, .9, -4.0), 38), uc=((3.4, 2.1, 1.0), (0, 1.0, -2.0)), yan=((7.6, 1.8, -3.1), (0, 1.0, -3.1)), on=((2.2, 1.9, -9.2), (0, 1.0, -2.5))))


def s_raiton_ikazuchi_unagi():
    ID = 'raiton_ikazuchi_unagi'; TUT = .8; HZ = -5.0
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []; k = 1 + .3 * AZ(t, .4, 1.2); r = min(1, u / .15); a = e[0]; b = np.array([0, 1.05, HZ + .45])
            if t > .15 and u < 0: fx.append((ID, 'topla', t, a, k * min(1, .3 + (t - .15) * 4), 0)); isik = [(a, .45)]
            if u >= 0 and u < 2.05:
                w = np.linspace(0, 1, 24) * r; D = b - a; sal = .55 * np.exp(-u * 3) + .10; Y = a + D * w[:, None] + np.stack([np.sin(w * 9 - u * 14) * sal * np.sin(np.pi * w), .25 * np.sin(np.pi * w) * (1 if u < .3 else .2) + np.cos(w * 7 - u * 11) * sal * .4 * np.sin(np.pi * w), 0 * w], 1)
                fx.append((ID, 'kement', u, (0, 0, 0), 1, 0, dict(yol=Y, yirt=AZ(u, 1.85, 2.05)))); d = birim_(Y[-1] - Y[-3]); isik = [((0, 1, HZ), .5 + .3 * (u * 2.5 % 1 < .3)), (a, .3)]
                if u < .2: fx.append((ID, 'uc', u, Y[-1], 1, math.atan2(-d[0], -d[2])))
                if u >= .15: fx.append((ID, 'sarma', u - .15, (0, 0, HZ), 1.05, 0)); iz = [(ID, 'iz', (0, 0, HZ), 2.7, 0, 1, 1)]
            if u >= 2.05: fx.append((ID, 'kopma', u - 2.05, (0, 0, HZ), 1, 0)); iz = [(ID, 'iz', (0, 0, HZ), 2.7, 0, max(0, 1 - (u - 2) / .8), 1)]
            return dict(govde=[g, hedef(C, min(u - .15, .62), (0, 0, HZ))], fx=fx, iz=iz, isik=isik, irenk=(.62, 1., .25))
        return f
    return dict(ad='Raiton: Ikazuchi Unagi (raiton_ikazuchi_unagi)', sahne=sahne, son=3.8, t0=1.2, anlar=[.2, .38, .8, 1.21, 1.27, 1.33, 1.42, 1.6, 1.8, 2.4, 3.3, 3.4], kam=dict(uc=((4.2, 2.2, .6), (0, 1.0, -2.6)), yan=((6.2, 1.8, -2.4), (0, 1.0, -2.4)), on=((1.7, 1.8, HZ - 2.6), (0, 1.0, HZ + 1.5))))


def birim_(v): return v / (np.linalg.norm(v) + 1e-9)


def s_raiton_raiju_tsuiga():
    ID = 'raiton_raiju_tsuiga'; TUT = .8; V = 24.; HZ = -10.
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []; k = 1 + .35 * AZ(t, .5, 1.3); s = u - .2; tc = (abs(HZ) - 1.9) / V; b = 1.25; x = lambda v: 1.5 * math.sin(math.pi * min(1, v / tc))
            if t > .3 and s < 0: fx.append((ID, 'topla', t, (e[0][0], 0, e[0][2]), k * min(1, .3 + (t - .3) * 4), 0)); isik = [((0, .3, -.8), .5)]
            if s >= 0: fx.append((ID, 'dogus', s, (0, 0, -.9), 1.1, 0))
            if 0 <= s < tc: q = np.array([x(s), 0, -1.0 - V * s]); y = math.atan2(-(x(s + .02) - x(s)), V * .02); fx.append((ID, 'kos', s, q, b, y)); isik = [(q + [0, .6, 0], 1.)]
            for j in range(3): v = .07 + j * .11; (s > v) and iz.append((ID, 'pati', (x(v) + .2 * (-1) ** j, 0, -1 - V * v), .9, 0, 1 - AZ(s, v, v + .8), 1))
            w = s - tc; p = np.array([0, 0, HZ + .2])
            if w >= 0: fx += [(ID, 'carp', w, p, 1.15, 0)] + hedefe(ID, C, w - .08, (0, 0, HZ), .8); isik = [((0, 1, HZ), guc(w, 1.4))]; iz = [(ID, 'iz', p, 5.8 * 1.15, 0, max(0, 1 - w / 1.8), 1)]
            return dict(govde=[g, hedef(C, w, (0, 0, HZ))], fx=fx, iz=iz, isik=isik, irenk=(.3, .85, 1.), sars=max(0, 1 - w / .25) * .8 if w >= 0 else 0)
        return f
    yk = lambda t: ((3.0, 1.5, -2.6), (0, .7, -.5)) if t < 1.52 else ((5.0, 1.5, -5.0), (.6, .6, -5.4)) if t < 1.80 else ((4.4, 2.3, HZ + 3.2), (0, .9, HZ))
    return dict(ad='Raiton: Raijū Tsuiga (raiton_raiju_tsuiga)', sahne=sahne, son=3.4, t0=1.3, anlar=[.25, .45, .9, 1.44, 1.51, 1.60, 1.68, 1.76, 1.87, 1.96, 2.1, 2.6], kam=dict(uc=yk, yan=((10.5, 2.0, -5.4), (0, .8, -5.4)), on=((2.2, 1.6, HZ - 3.6), (0, .8, -4))))


def s_raisen():
    ID = 'raisen'; TUT = .5; V = 40.; HZ = -9.
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []; tc = (abs(HZ) - .8) / V; sp = [np.array([(k - 1.5) * .05 * 8 * .55, 1.0 + .16 * ((k * 2) % 3), HZ + .28]) for k in range(4)]; yw = lambda q: 0
            if t > .08 and u < .3: fx.append((ID, 'topla', t, e[0], min(1, .3 + (t - .08) * 5), .9 if u < .2 else -.4)); isik = [(e[0], .4)]
            for k in range(4):
                s = u - .3 - k * .05; q0 = np.array([.42, 1.28, -.5])
                if 0 <= s < tc: q = q0 + (sp[k] - q0) * s / tc; a_ = (-1) ** k * .7; fx.append((ID, 'ucus', s, q, 1.1, 0, dict(R=np.array([[math.cos(a_), -math.sin(a_), 0], [math.sin(a_), math.cos(a_), 0], [0, 0, 1.]])))); isik.append((q, .5))
                if s >= tc: fx.append((ID, 'carp', s - tc, sp[k], 1.1, 0)); isik.append((sp[k], guc(s - tc, .6, .25)))
            w = u - .3 - tc
            if w > .20 and w < .9:
                for k in range(3): d = sp[k + 1] - sp[k]; L = np.linalg.norm(d); y = d / L; x = birim_(np.cross(y, [0, 0, 1.])); fx.append((ID, 'bag', w + k * .1, sp[k], (1.6, L, 1.6), 0, dict(R=np.stack([x, np.cross(x, y) * 1., -y * 1.], 1) @ np.diag([1, 1, 1]), yirt=AZ(w, .7, .9))))
                fx += hedefe(ID, C, w - .1, (0, 0, HZ), .5)
            if w > 0: iz = [(ID, 'iz', (0, 0, HZ + .5), 2.0, 0, max(0, 1 - w / 1.2), 1)]
            return dict(govde=[g, hedef(C, w, (0, 0, HZ))], fx=[(o[0], o[1], o[2], o[3], (o[4][0], o[4][2], o[4][1]) if np.ndim(o[4]) else o[4], *o[5:]) for o in fx], iz=iz, isik=isik[-4:], irenk=(.45, .72, 1.))
        return f
    yk = lambda t: ((-1.9, 1.7, -2.4), (0, 1.15, -.2)) if t < .98 else ((2.6, 1.6, -2.0), (0, 1.15, -1.2)) if t < 1.22 else ((2.4, 1.6, HZ + 2.6), (0, 1.0, HZ))
    return dict(ad='Raisen (raisen)', sahne=sahne, son=2.9, t0=.8, anlar=[.12, .3, .6, .95, 1.09, 1.12, 1.18, 1.32, 1.36, 1.5, 1.65, 2.2], kam=dict(uc=yk, yan=((7.5, 1.8, -4.4), (0, 1.1, -4.4)), on=((1.4, 1.7, HZ - 3.), (0, 1.1, -3))))


def s_thunderbolt():
    ID = 'thunderbolt'; TUT = .8; HZ = -9.; Q = [(0, 0), (1.7, .6), (-1.5, 1.3), (.5, -1.7)]
    def sahne(C):
        def f(t):
            g, u, e = yapan(C, ID, t, TUT); fx = []; iz = []; isik = []; m = (e[0] + e[1]) / 2; k = 1 + .35 * AZ(t, .45, 1.25)
            if .2 < t and u < .3: fx.append((ID, 'topla', t, m, k * min(1, .3 + (t - .2) * 4), 0)); isik = [(m, .5)]
            if u > .24: fx.append((ID, 'ip', u - .24, m + [0, .2, 0], 1, 0))
            for j, (x, z) in enumerate(Q):
                w = u - .35 - j * .12 + .05; p = (x, 0, HZ + z)
                if w >= 0: fx.append((ID, 'yildirim', w, p, 1, j * 2.1))
                if w >= .05: isik.insert(0, ((x, .8, HZ + z), guc(w - .05, 1.1, .35))); iz.insert(0, (ID, 'iz', p, 4.2, j * 1.3, max(0, 1 - w / 2.2), 1)); fx.append((ID, 'cam', min(w - .05, .15), p, .9 + .12 * (j % 2), j * 1.7))
            h0 = u - .35; fx += hedefe(ID, C, h0 - .02, (0, 0, HZ), 1.0)
            return dict(govde=[g, hedef(C, h0, (0, 0, HZ))], fx=fx, iz=iz, isik=isik[:4], irenk=(.62, .74, 1.), sars=max(0, 1 - ((h0 % .12) if h0 < .48 else h0 - .36) / .25) * .9 if h0 >= 0 else 0)
        return f
    yk = lambda t: ((3.2, 1.3, -2.6), (0, 1.25, -.2)) if t < 1.56 else ((5.2, 2.0, -1.8), (.2, 2.6, HZ))
    return dict(ad='Raiton: Sandāboruto (thunderbolt)', sahne=sahne, son=3.8, t0=1.25, anlar=[.15, .4, .9, 1.45, 1.55, 1.57, 1.60, 1.66, 1.74, 1.88, 2.1, 3.2], kam=dict(uc=yk, yan=((17, 3.0, -5), (0, 3.2, -5)), on=((3.0, 2.2, HZ - 7), (0, 2.6, HZ + 2))))
