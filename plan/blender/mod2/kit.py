"""Mod parçaları kiti: kemik köküne göre, oyun uzayı (+X sol, +Y yukarı, +Z ön, metre). Köşe: yer, kök, uv, renk=(tohum, salınım payı, oyuk/sırt, tür)."""
import bpy, math, random, json
from mathutils import Vector as V, noise
KOK = "D:/Naruto 3D Game/"; P = {}
S, C, PI = math.sin, math.cos, math.pi
def par(ad): return P.setdefault(ad, dict(v=[], k=[], uv=[], c=[], i=[]))
def izgara(ad, nu, nv, f, renk, kapali=False, kok=None):   # f(u,v)->V ; renk(u,v)->(r,g,b,a)
    q = par(ad); b = len(q["v"])
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, w = i / nu, j / nv; p = V(f(u, w)); q["v"].append(p); q["k"].append(V(kok) if kok is not None else p); q["uv"].append((u, w)); q["c"].append(renk(u, w))
    for j in range(nv):
        for i in range(nu): a = b + j * (nu + 1) + i; q["i"] += [a, a + nu + 1, a + 1, a + 1, a + nu + 1, a + nu + 2]
def egri(N, t):   # Catmull-Rom
    n = len(N) - 1; x = min(max(t, 0), .99999) * n; i = int(x); t = x - i; a, b, c, d = (V(N[min(max(i + o, 0), n)]) for o in (-1, 0, 1, 2)); return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
def boru(ad, N, R, nj=24, m=12, yas=1., yon=(0, 0, 1), tur=0., sal=None, tohum=0., yiv=None):   # değişen yarıçaplı kavisli boru; yas: yon doğrultusunda basıklık
    Rf = (lambda s: egri([(r, 0, 0) for r in R], s).x) if not callable(R) else R; O = [egri(N, j / nj) for j in range(nj + 1)]; F = []; u = V(yon)
    for j, o in enumerate(O): t = (O[min(nj, j + 1)] - O[max(0, j - 1)]).normalized(); u = (u - t * u.dot(t)); u = u.normalized() if u.length > 1e-4 else t.orthogonal().normalized(); F.append((u.copy(), t.cross(u)))
    def f(a, s):
        j = min(nj, int(round(s * nj))); e, g = F[j]; r = max(.0006, Rf(s)); fi = a * 2 * PI; k = 1 + (yiv(a, s) if yiv else 0); return O[j] + (g * C(fi) + e * S(fi) * yas) * r * k
    izgara(ad, m, nj, f, lambda a, s: (tohum % 1, sal(s) if sal else s, .5 + .5 * abs(S(a * 2 * PI)), tur), kok=N[0])
def kure(ad, o, r, tur=0., n=20): izgara(ad, n * 2, n, lambda u, w: V(o) + V((S(w * PI) * C(-u * 2 * PI), C(w * PI), S(w * PI) * S(-u * 2 * PI))) * r, lambda u, w: (0, 0, 1, tur), kok=o)
def etek(ad, y0, boy, rx, rz, acil, on=.16, dal=(5, .10), yirtik=.0, tur=0., nu=84, nv=20, arka=0., tohum=.3, zk=0.):
    """belden sarkan önü açık etek: on = ön açıklık (yarım açı / pi), acil = etek ucunda dışa açılma"""
    def f(u, s):
        a = PI * on + u * 2 * PI * (1 - on); ka = .5 - .5 * C(a); d = acil * s ** 1.35 * (1 + dal[1] / max(acil, .01) * S(a * dal[0] + tohum * 9) * s) + arka * ka * s ** 1.6
        y = y0 - boy * s * (1 + yirtik * (noise.noise(V((a * 3.1, tohum * 7, 0))) + .5 * noise.noise(V((a * 9, 3, 1)))) * s); return V((S(a) * (rx + d), y, C(a) * (rz + d) + zk))
    izgara(ad, nu, nv, f, lambda u, s: (tohum, s, .5 + .5 * S((PI * on + u * 2 * PI * (1 - on)) * dal[0] + tohum * 9), tur))
def manset(ad, sg, x0, x1, r0, r1, dus=.05, tur=0., tohum=.1):   # ön kolda çan ağızlı yen (kol dinlenmede ±x)
    izgara(ad, 26, 10, lambda u, s: V((sg * (x0 + (x1 - x0) * s), -C(u * 2 * PI) * (r0 + (r1 - r0) * s ** 1.7) - dus * s ** 1.5 * (.5 + .5 * C(u * 2 * PI)), S(u * 2 * PI) * (r0 + (r1 - r0) * s ** 1.7) * .9)), lambda u, s: (tohum, s * .7, .5 + .5 * S(u * 2 * PI * 4), tur))
def alev(ad, kok, yon, uz, gen, kiv=.12, tur=0., nj=16, m=10, yas=.5, tohum=0., yuk=.9):   # saçtan / omuzdan yükselen yumuşak chakra tutamı
    d = V(yon).normalized(); kok = V(kok); y = d.cross(V((0, 1, 0))); y = y.normalized() if y.length > .05 else V((1, 0, 0))
    N = [kok + d * uz * .5 * S(min(1, s * 1.1) * PI / 2) + V((0, 1, 0)) * uz * yuk * s ** 1.3 + y * kiv * uz * S(s * 5 + tohum * 6) * s for s in (0, .2, .4, .6, .8, 1)]
    boru(ad, N, lambda s: gen * (S(PI * min(1, (s * .9 + .12)) ** .6) ** .9) * (1 - .3 * s) if s < .999 else .0005, nj, m, yas, d, tur, lambda s: s, tohum)
def yaz(on):
    D = KOK + "_tmp/mod/mod2/"
    for ad, q in P.items():
        json.dump(dict(v=[round(x, 4) for p in q["v"] for x in p], k=[round(x, 4) for p in q["k"] for x in p], uv=[round(x, 4) for p in q["uv"] for x in p], c=[round(x, 3) for p in q["c"] for x in p], i=q["i"], duz=q.get("duz", 0)), open(D + ad + ".json", "w"))
        me = bpy.data.meshes.new(ad); me.from_pydata([(p.x, -p.z, p.y) for p in q["v"]], [], [q["i"][k:k + 3] for k in range(0, len(q["i"]), 3)]); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); print("PARCA %-26s kose %5d ucgen %5d" % (ad, len(q["v"]), len(q["i"]) // 3))
    bpy.ops.wm.save_as_mainfile(filepath=KOK + "plan/blender/mod2/%s.blend" % on); print("MOD2_OK")
