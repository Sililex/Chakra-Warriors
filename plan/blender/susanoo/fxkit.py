"""Efekt takımı: katı, opak, bantlı parçalar; her düğümün kendi canlandırması. Birim 1.8'lik gövde (oyunda H/1.8 ile çarpılır), ön +Z, yer y=0.
Düğüm adı 'yer_*' = zemine oturtulur (oyun her birinin y'sini arazi yüksekliğine çeker), 'hava_*' = havada."""
from silah2 import *
import random
R_ = random.Random(7)
class Fx:
    def __init__(s, ad, T=2.0): s.ad, s.T, s.n = ad, T, []
    def ekle(s, p, o, keys, rol="yer"):
        """keys: (sn, kayma, (eksen, derece) | None, ölçek)"""
        p.name = "%s_%02d_%s" % (rol, len(s.n), p.name); s.n.append((p, V(o), keys)); return p
    def cik(s, p, o, t, d=.12, sc=1.0, gom=None, r=None, bit=None, rol="yer", yuk=.3):
        """yerden fırla (aşırı çıkıp oturur); gom: bu saniyede geri gömülür"""
        k = [(0, (0, -yuk, 0), r, .001), (max(.001, t - .001), (0, -yuk, 0), r, .001), (t + d * .6, (0, yuk * .14, 0), None, sc * 1.1), (t + d, (0, 0, 0), None, sc)]
        if gom: k += [(gom, (0, 0, 0), None, sc), (gom + .35, (0, -yuk * 1.3, 0), None, sc * .8)]
        return s.ekle(p, o, k, rol)
    def an(s, p, o, t0, t1, s0=.6, s1=1.0, hiz=(0, 0, 0), r=None, rol="hava"):
        """anlık çakan parça: keskin gir, keskin sön"""
        return s.ekle(p, o, [(0, (0, 0, 0), None, .001), (max(.001, t0 - .001), (0, 0, 0), None, .001), (t0, (0, 0, 0), None, s0), (lerp(t0, t1, .3), tuple(V(hiz) * .5), None, s1), (lerp(t0, t1, .75), tuple(V(hiz) * .85), r, s1 * .95), (t1, hiz, r, .001)], rol)
    def obj(s):
        L = []
        for p, o, keys in s.n:
            ob = p.obj(smooth=30); ob.rotation_mode = "QUATERNION"; b = V((o.x, -o.z, o.y)); pq = None
            for t, l, r, sc in keys:
                f = t * FPS_; ob.location = b + V((l[0], -l[2], l[1])); ob.scale = (sc,) * 3 if not isinstance(sc, tuple) else (sc[0], sc[2], sc[1])
                q = Quaternion(V((r[0][0], -r[0][2], r[0][1])), math.radians(r[1])) if r else Quaternion()
                if pq and pq.dot(q) < 0: q = -q
                pq = q; ob.rotation_quaternion = q
                for c in ("location", "scale", "rotation_quaternion"): ob.keyframe_insert(c, frame=f)
            for fc in ob.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation = "LINEAR"
            L.append(ob)
        return L
    def tris(s): return sum(p.tris() for p, *_ in s.n)
FPS_ = 30
def rr(a, b): return R_.uniform(a, b)
def tas(p, c, r, role=TAS, ust=TASA, xf=None, n=6, h=None):
    """yarık kaya levhası: düzensiz çokgen, açık üst yüz, koyu kırık kenar"""
    ol = [(cos(TAU * k / n + rr(-.25, .25)) * r * rr(.72, 1.1), sin(TAU * k / n + rr(-.25, .25)) * r * rr(.72, 1.1)) for k in range(n)]
    p.slab(ol, h or r * .5, ust, mv(*c) @ (xf or rot(X, 90)), role, inset=r * .12)
def yarik(fx, pts, w, t0, hiz=9.0, ad="yarik", yuk=.16, ic=ACIK, taslar=True, adim=.45, gom=None):
    """zemini yaran çatlak: yol boyunca kısa ayrı parçalar (her biri araziye ayrı oturur). İçi parlak bant, iki yanı kalkmış kaya kenarı"""
    P_ = [V((x, 0, z)) for x, z in pts]; L = sum((b - a).length for a, b in zip(P_, P_[1:])); n = max(1, round(L / adim)); prev = None
    def at(u):
        d = u * L
        for a, b in zip(P_, P_[1:]):
            l = (b - a).length
            if d <= l + 1e-6: return a.lerp(b, d / l), (b - a).normalized()
            d -= l
        return P_[-1], (P_[-1] - P_[-2]).normalized()
    J_ = [rr(-1, 1) * w * .5 if 0 < i < n else 0 for i in range(n + 1)]; W_ = [w * (1 - .75 * (i / n) ** 1.6) * rr(.8, 1.15) if i < n else .01 for i in range(n + 1)]
    for i in range(n):
        (a, da), (b, db) = at(i / n), at((i + 1) / n); sa, sb = V((da.z, 0, -da.x)), V((db.z, 0, -db.x)); a, b = a + sa * J_[i], b + sb * J_[i + 1]; m = (a + b) / 2; p = P(ad)
        q = lambda c, s_, k, y: c - m + s_ * k + V((0, y, 0)); wa, wb = W_[i], W_[i + 1]
        for k0, y, r_ in ((1.0, .012, KOYU), (.62, .02, PLAKA if ic == ACIK else TASK), (.3, .028, ic)): vs = [q(a, sa, wa * k0, y), q(b, sb, wb * k0, y), q(b, sb, -wb * k0, y), q(a, sa, -wa * k0, y)]; p._add(vs, [[0, 1, 2, 3]] if (vs[1] - vs[0]).cross(vs[2] - vs[0]).y > 0 else [[3, 2, 1, 0]], r_)
        if taslar:
            for sg in (1, -1):
                l = (b - a).length; o_ = (a + b) / 2 - m + (sa + sb).normalized() * sg * ((wa + wb) / 2 + yuk * .35); dr = (b - a).normalized(); up = (V((0, 1, 0)) + (sa * sg) * rr(-.9, -.4)).normalized(); tas(p, (0, 0, 0), l * .52, TASK if i % 2 else TAS, TASA if (i + sg) % 3 else TAS, xf=Matrix.Translation(o_ + V((0, yuk * .3 * (1 - .6 * i / n), 0))) @ frame((0, 0, 0), up, dr), n=5, h=yuk * .9 * (1 - .6 * i / n))
        t = t0 + i * (L / n) / hiz; fx.cik(p, m, t, .1, yuk=yuk * 1.6, gom=gom)
def parca(fx, o, n, r, v, t0, T=.9, yon=None, roller=(TAS, TASA)):
    """fırlayan taş parçaları: gerçek balistik yol, sekmeden gömülür"""
    for k in range(n):
        p = P("parca"); s_ = r * rr(.5, 1.2); tas(p, (0, 0, 0), s_, roller[0], roller[1], n=5, h=s_ * rr(.7, 1.2)); a = TAU * k / n + rr(-.3, .3); d = V((sin(a), 0, cos(a))) if yon is None else (V(yon) + V((sin(a), 0, cos(a))) * .45); vv = d * v * rr(.5, 1.1) * .45 + V((0, v * rr(.7, 1.2), 0)); ax = V((rr(-1, 1), rr(-1, 1), rr(-1, 1))).normalized(); g = 2 * vv.y / (T * .85)
        keys = [(0, (0, 0, 0), None, .001), (max(.001, t0 - .001), (0, -.05, 0), None, .001)] + [(t0 + T * u, tuple(vv * (T * u) + V((0, -.5 * g * (T * u) ** 2, 0))), (ax, 420 * u), 1.0 if u < .85 else .001) for u in (0.0, .15, .3, .45, .6, .75, .86, 1.0)]
        fx.ekle(p, o, keys, "hava")
def levha(fx, o, yon, h, w, t, egim=25, ad="levha", d=.13, gom=None, ust=TASA, sivri=.55, bant=True):
    """yerden kalkan dik kaya levhası; yon'a doğru yatık; ön yüzünde muhafız renginde kesik damar"""
    p = P(ad); yon = V(yon).normalized(); M = frame((0, 0, 0), yon, (0, 1, 0)) @ rot(X, egim); ol = [(-w * .5, -h * .3), (w * .5, -h * .3), (w * rr(.4, .55), h * sivri), (w * rr(-.1, .2), h), (-w * rr(.4, .5), h * sivri * rr(.7, 1))]; p.slab(ol, w * .34, ust, M, TAS, inset=w * .07)
    if bant: p.slab([(-w * .12, -h * .1), (w * .06, -h * .1), (w * .14, h * .3), (0, h * .62), (-w * .04, h * .3)], w * .4, ACIK, M, KENAR, inset=w * .02)
    fx.cik(p, o, t, d, yuk=h * .9, gom=gom)
def yay_iz(fx, A, B, t, ad="iz", kal=.012, omur=.16):
    """gerçek namlu yolundan kesik izi: A iç, B uç noktaları (kare başına), t kare anları. 3 sert bant, iki uçta sivrilir"""
    if len(A) > 2: N = (len(A) - 1) * 4 + 1; t = [lerp(t[0], t[-1], k / (N - 1)) for k in range(N)]; A, B = [cr(A, k / (N - 1)) for k in range(N)], [cr(B, k / (N - 1)) for k in range(N)]
    n = len(A); S = 4 if n > 6 else max(1, (n - 1) // 2)
    for s_ in range(S):
        i0, i1 = round(s_ * (n - 1) / S), round((s_ + 1) * (n - 1) / S); p = P(ad); m = (A[(i0 + i1) // 2] + B[(i0 + i1) // 2]) / 2
        for u0, u1, r_ in ((0, .45, ANA), (.45, .82, ACIK), (.82, 1.0, KEMIK)):
            vs, fs = [], []
            for i in range(i0, i1 + 1):
                e = sin(pi * lerp(.02, .98, i / (n - 1))) ** .8 * .85; a, b = B[i].lerp(A[i], e), B[i]; nx = (A[min(n - 1, i + 1)] - A[max(0, i - 1)]).cross(b - a); nx = nx.normalized() * kal if nx.length > 1e-6 else V((0, kal, 0)); vs += [a.lerp(b, u0) + nx - m, a.lerp(b, u1) + nx - m, a.lerp(b, u1) - nx - m, a.lerp(b, u0) - nx - m]
            for i in range(i1 - i0):
                for k in range(4): fs.append([i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k])
            fs += [[3, 2, 1, 0], [(i1 - i0) * 4 + k for k in range(4)]]; p._add(vs, fs, r_)
        fx.ekle(p, m, [(0, (0, 0, 0), None, .001), (max(.001, t[i0] - .001), (0, 0, 0), None, .001), (t[i0], (0, 0, 0), None, 1), (t[i1] + omur, (0, 0, 0), None, 1), (t[i1] + omur + .05, (0, 0, 0), None, .001)], 'hava')
def cember(fx, o, R, n, t, h, w, egim=30, a0=0, a1=TAU, gom=None, bant=False):
    for k in range(n): a = lerp(a0, a1, (k + .5) / n); d = V((sin(a), 0, cos(a))); levha(fx, V(o) + d * R, d, h * rr(.75, 1.2), w, t + rr(0, .05), egim, gom=gom, bant=bant)
def cakma(fx, o, r, t, n=8, yon=(0, 0, 1)):
    """vuruş çakması: sert yıldız, 2 bant"""
    M = frame((0, 0, 0), yon)
    for q, r_, d in ((1, ANA, 0), (.68, KEMIK, .02)): p = P("cakma"); p.slab([(cos(pi * k / n) * r * q * (1 if k % 2 == 0 else .38) * (1.25 if k % 4 == 0 else 1), sin(pi * k / n) * r * q * (1 if k % 2 == 0 else .38)) for k in range(2 * n)], .03 + d * 2, r_, M, KENAR if q == 1 else KEMIK); fx.an(p, o, t, t + .2 - d, .4, 1)
