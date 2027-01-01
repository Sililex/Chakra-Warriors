"""DUZ CATI (2026-12-23, hedef refs/sokak/konoha_sokak.png): sivri catili uc ev (ev_a, ev_b, ev_c) duvar ustunden kesilir; yerine kiremit sacak + yurunur teras,
tel orgu korkuluk, su deposu, cati kapisi, yagmur borusu. Yuvarlak kule_b ve blok_b'nin duz catisina da korkuluk. ev_seti.py cagirir (g: gorunen ag, kg: carpisma agi)."""
import bmesh, math, random
import numpy as np
from mathutils import Vector as V, Matrix
SIVA2, SIVA, AHS, TAS, MET, KIR, BET, DUZ = range(8)      # K3 dizisinin katmanlari
OL = (.25, .25, .5, .25, .5, .5, .333, .2)
C = dict(siva=(.96, .84, .58), beyaz=(.91, .87, .74), bant=(.63, .49, .29), beton=(.56, .53, .44), depo=(.62, .62, .56), metal=(.26, .28, .28), koyu=(.1, .105, .11), ahs=(.11, .05, .02), kapi=(.33, .13, .05), cam=(.07, .15, .21), yes=(.08, .22, .05))


def yuz(g, P, renk, ly, n=None, cati=0., uv=None):
    P = [V(p) for p in P]; N = (P[1] - P[0]).cross(P[-1] - P[0])
    if n is not None and N.dot(V(n)) < 0: P = P[::-1]; uv = uv[::-1] if uv else None; N = -N
    f = g.faces.new([g.verts.new(p) for p in P]); L = g.loops.layers.uv['UVMap'], g.loops.layers.uv['K'], g.loops.layers.float_color['Col']; a = max(range(3), key=lambda i: abs(N[i])); o = OL[ly]
    for i, l in enumerate(f.loops):
        p = P[i]; l[L[0]].uv = uv[i] if uv else [q * o for q in ((p.x, p.y) if a == 2 else (p.y, p.z) if a == 0 else (p.x, p.z))]
        l[L[1]].uv = ((ly + .5) / 8, cati); l[L[2]] = (*renk, 1)
    return f


def kt(g, c, s, renk, ly, R=None, alt=True, cati=0.):      # kutu: merkez, boy
    c = V(c); R = R or Matrix.Identity(3); q = lambda *a: c + R @ V([a[i] * s[i] / 2 for i in range(3)]); k = lambda t: tuple(v * t for v in renk)
    for ax in range(3):
        for i in (-1, 1):
            if ax == 2 and i < 0 and not alt: continue
            b = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = [q(*[i if j == ax else t[0 if j == (ax + 1) % 3 else 1] for j in range(3)]) for t in b]; yuz(g, P, k(.6 if ax == 2 and i < 0 else 1. if ax == 2 else .93), ly, R @ V([i if j == ax else 0 for j in range(3)]), cati)


def sil_(g, x, y, z0, z1, r, renk, ly, n=20, r2=None, ust=True):
    r2 = r if r2 is None else r2; f = lambda i, z, q: V((x + q * math.cos(i * 6.28318 / n), y + q * math.sin(i * 6.28318 / n), z)); o = OL[ly]
    for i in range(n):
        m = f(i + .5, 0, 1) - V((x, y, 0)); w = 6.283 * r / n; yuz(g, [f(i, z0, r), f(i + 1, z0, r), f(i + 1, z1, r2), f(i, z1, r2)], renk, ly, m, 0, [(i * w * o, z0 * o), ((i + 1) * w * o, z0 * o), ((i + 1) * w * o, z1 * o), (i * w * o, z1 * o)])
    if ust: yuz(g, [f(i, z1, r2) for i in range(n)], renk, ly, (0, 0, 1))


def boru(g, P, r, renk, ly=MET, n=8):
    P = [V(p) for p in P]
    for a, b in zip(P, P[1:]):
        d = (b - a).normalized(); u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); a, b = a - d * r * .6, b + d * r * .6
        for i in range(n):
            e = [u * math.cos((i + k) * 6.28318 / n) + w * math.sin((i + k) * 6.28318 / n) for k in (0, 1)]; yuz(g, [a + e[0] * r, a + e[1] * r, b + e[1] * r, b + e[0] * r], renk, ly, e[0] + e[1])
        for p, s in ((a, -1), (b, 1)): yuz(g, [p + (u * math.cos(i * 6.28318 / n) + w * math.sin(i * 6.28318 / n)) * r for i in range(n)], renk, ly, d * s)


def tel(g, kg, P, z, h=.95, kapali=True, aralik=.3):
    """tel orgu korkuluk: dikme, ust / alt ray, capraz orgu (iki yuzlu ince serit); carpismasi ince perde"""
    n = len(P)
    for i in range(n if kapali else n - 1):
        a, b = V((*P[i], z)), V((*P[(i + 1) % n], z)); L = (b - a).length; d = (b - a) / L; nn = V((-d.y, d.x, 0)); R = Matrix((d, nn, V((0, 0, 1)))).transposed(); k = max(1, round(L / 1.7)); U = V((0, 0, 1))
        for j in range(k): kt(g, a + d * L * j / k + U * (h / 2 + .02), (.06, .06, h + .08), C['koyu'], MET, R, False)
        for zz, s in ((h, .055), (.08, .04)): kt(g, (a + b) / 2 + U * zz, (L, s, s), C['koyu'], MET, R)
        H = h - .12; t = -H; w = .013
        while t < L:      # iki yonde capraz teller, dikdortgene kirpilir
            for yon in (0, 1):
                s0, s1 = max(0., -t), min(H, L - t)
                if s1 - s0 > .04:
                    f = lambda s: a + d * (t + s) + U * (.1 + (s if yon == 0 else H - s)); p, q = f(s0), f(s1); c = (q - p).normalized().cross(nn) * w
                    for y in (-1, 1): yuz(g, [p - c, q - c, q + c, p + c], C['metal'], MET, nn * y)
            t += aralik
        kt(kg, (a + b) / 2 + U * h / 2, (L, .07, h), (1, 1, 1), 0, R)


def sacak(g, kg, P, z, tile, rib, gen=.85, dus=.42):
    """P saat yonunun tersine dikdortgen; disari egik kiremit sacak + cita"""
    n = len(P); cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; ot = lambda p, q: V((p[0] + q * (1 if p[0] > cx else -1), p[1] + q * (1 if p[1] > cy else -1), 0))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; A, B, A2, B2 = V((*a, z)), V((*b, z)), ot(a, gen) + V((0, 0, z - dus)), ot(b, gen) + V((0, 0, z - dus)); d = (B - A).normalized(); no = V((d.y, -d.x, 0)); L = (B - A).length; w = math.hypot(gen, dus); u = lambda p: ((p - A).dot(d) * .5, (0 if abs(p.z - z) < 1e-4 else -w) * .5)
        Q = [A2, B2, B, A]; yuz(g, Q, tile, KIR, no + V((0, 0, 2)), 1., [u(p) for p in Q]); al = V((0, 0, -.11)); yuz(g, [p + al for p in Q], C['ahs'], AHS, -no * .1 - V((0, 0, 2))); yuz(g, [A2 + al, B2 + al, B2, A2], tuple(v * .7 for v in tile), KIR, no, 1.)
        yuz(kg, Q, (1, 1, 1), 0, no + V((0, 0, 2))); yuz(kg, [p + al for p in Q], (1, 1, 1), 0, -V((0, 0, 1)))
        k = round((L + 2 * gen) / .42)
        for j in range(k + 1):
            t = -gen + (L + 2 * gen) * j / k; e = 1 - max(0, -t, t - L) / gen      # kosede cita, mahya cizgisinde biter
            p, q = A + d * t + no * gen * (1 - e) + V((0, 0, -dus * (1 - e))), A + d * t + no * gen + V((0, 0, -dus))
            if (q - p).length < .12: continue
            y = (q - p).normalized(); x = d; R = Matrix((x, y, x.cross(y))).transposed(); kt(g, (p + q) / 2 + V((0, 0, .03)), (.09, (q - p).length + .04, .07), rib, KIR, R, False, .62)


def parapet(g, kg, P, z, b, t=.2, ic=()):
    n = len(P); cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
    for i in range(n):
        a, c = V((*P[i], 0)), V((*P[(i + 1) % n], 0)); L = (c - a).length; d = (c - a) / L; no = V((d.y, -d.x, 0)); m = (a + c) / 2 - no * t / 2; R = Matrix((d, -no, V((0, 0, 1)))).transposed()
        kt(g, m + V((0, 0, z + b / 2 - .15)), (L, t, b + .3), C['siva'], SIVA, R); kt(g, m + V((0, 0, z + b + .04)), (L + .08, t + .1, .09), C['bant'], SIVA, R); kt(kg, m + V((0, 0, z + b / 2)), (L, t + .06, b + .16), (1, 1, 1), 0, R)


def depo(g, kg, x, y, z, r, b, ayak=.45):
    kt(g, (x, y, z + .05), (r * 2 + .2, r * 2 + .2, .1), C['beton'], BET, None, False); [kt(g, (x + a * r * .62, y + c * r * .62, z + ayak / 2 + .05), (.1, .1, ayak), C['koyu'], MET, None, False) for a in (-1, 1) for c in (-1, 1)]
    z += ayak; sil_(g, x, y, z, z + b, r, C['depo'], MET); [sil_(g, x, y, z + b * k - .05, z + b * k + .05, r + .035, tuple(v * .72 for v in C['depo']), MET) for k in (.12, .5, .9)]; sil_(g, x, y, z + b, z + b + .24, r, tuple(v * .92 for v in C['depo']), MET, 20, r * .45); sil_(g, x, y, z + b + .24, z + b + .36, r * .2, C['koyu'], MET, 10); yuz(g, [(x + r * math.cos(i * .314), y - r * math.sin(i * .314), z) for i in range(20)], C['koyu'], MET, (0, 0, -1))
    sil_(kg, x, y, z - ayak, z + b + .2, r, (1, 1, 1), 0, 12)


def kapi_evi(g, kg, x, y, z, yon=1, renk='beyaz'):      # catiya cikan merdivenin kulubesi, kapisi -Y (yon=1) ya da +Y
    w, d, h = 1.7, 1.9, 2.25; kt(g, (x, y, z + h / 2), (w, d, h), C[renk], SIVA2, None, False); kt(g, (x, y - yon * .12, z + h + .06), (w + .35, d + .55, .13), C['beton'], BET); Y = y - yon * (d / 2 + .03); kt(g, (x, Y, z + 1.), (.98, .08, 2.), C['ahs'], AHS, None, False); kt(g, (x, Y - yon * .03, z + .97), (.82, .06, 1.86), C['kapi'], AHS, None, False); kt(g, (x + .28, Y - yon * .07, z + .95), (.05, .05, .16), C['metal'], MET)
    kt(kg, (x, y, z + h / 2 + .06), (w, d, h + .12), (1, 1, 1), 0)


def dongu(g, kg, x, y, z):      # klima dis unitesi
    kt(g, (x, y, z + .42), (.95, .42, .66), (.6, .6, .55), MET, None, True); kt(g, (x, y - .22, z + .42), (.6, .03, .5), C['koyu'], MET); [kt(g, (x + s * .36, y, z + .05), (.08, .4, .1), C['koyu'], MET) for s in (-1, 1)]; kt(kg, (x, y, z + .4), (.95, .42, .8), (1, 1, 1), 0)


def baca(g, kg, x, y, z, b=.9): boru(g, [(x, y, z - .05), (x, y, z + b), (x + .26, y, z + b + .12)], .1, C['metal']); kt(kg, (x, y, z + b / 2), (.2, .2, b), (1, 1, 1), 0)


def saksilar(g, kg, x, y, z, n=3, tohum=1):      # cati bahcesi: tahta kasada yesillik
    R = random.Random(tohum); w = .75 * n; kt(g, (x, y, z + .18), (w, .55, .36), C['kapi'], AHS, None, False); kt(kg, (x, y, z + .3), (w, .55, .6), (1, 1, 1), 0)
    for i in range(n * 4):
        a = R.uniform(0, 6.28); p = V((x + R.uniform(-.44, .44) * w, y + R.uniform(-.18, .18), z + .34)); h = R.uniform(.25, .5); e = V((math.cos(a), math.sin(a), 0)); t = R.uniform(.7, 1.4)
        for s in (-1, 1): yuz(g, [p - e * .05, p + e * .05, p + e * .2 * s + V((0, 0, h)), p - e * .12 + V((0, 0, h * .8))], tuple(v * t for v in C['yes']), DUZ, V((-e.y, e.x, 0)) * s)


def camasir(g, kg, a, b, z, tohum=2):      # iki dikme arasinda ip + carsaf
    R = random.Random(tohum); a, b = V((*a, z)), V((*b, z)); d = (b - a).normalized(); L = (b - a).length; nn = V((-d.y, d.x, 0)); [kt(g, p + V((0, 0, .95)), (.07, .07, 1.9), C['kapi'], AHS) for p in (a, b)]; boru(g, [a + V((0, 0, 1.8)), (a + b) / 2 + V((0, 0, 1.7)), b + V((0, 0, 1.8))], .012, C['koyu'], MET, 4); u = .25
    while u < L - .8:
        w = R.uniform(.55, .95); h = R.uniform(.7, 1.1); r = R.choice(((.85, .83, .76), (.55, .12, .08), (.16, .3, .5), (.8, .62, .25)))
        for s in (-1, 1): p, q = a + d * u + V((0, 0, 1.73)), a + d * (u + w) + V((0, 0, 1.72)); yuz(g, [p - V((0, 0, h)) + nn * .05, q - V((0, 0, h)) - nn * .04, q, p], r, DUZ, nn * s)
        u += w + .12


def kes(g, zk, disari, gec=None):
    """duvar ustunden yukarisi ve eski sacagin asagi sarkan kenari gider. disari(x, y): govde disina uzaklik; gec(f): dokunulmayacak yuz"""
    k = g.loops.layers.uv.get('K'); D = []
    for f in g.faces:
        if gec and gec(f): continue
        c = f.calc_center_median(); u = f.loops[0][k].uv if k else None
        if (c.z > zk - .75 and u and u.y > .3 and disari(c.x, c.y) > -.3) or (c.z > zk - .75 and disari(c.x, c.y) > .22) or (c.z > zk - .3 and u and u.y > .3): D.append(f)
    bmesh.ops.delete(g, geom=D, context='FACES'); F = [f for f in g.faces if not (gec and gec(f))]; E = {e for f in F for e in f.edges}; W = {v for f in F for v in f.verts}
    bmesh.ops.bisect_plane(g, geom=list(W) + list(E) + F, plane_co=(0, 0, zk), plane_no=(0, 0, 1), clear_outer=True); bmesh.ops.delete(g, geom=[v for v in g.verts if not v.link_faces], context='VERTS')


dk = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
ic = lambda P, q: [(x + (q if x < sum(a for a, _ in P) / len(P) else -q), y + (q if y < sum(b for _, b in P) / len(P) else -q)) for x, y in P]
dis = lambda *R: lambda x, y: min(max(x0 - x, x - x1, y0 - y, y - y1) for x0, x1, y0, y1 in R)


def uygula(g, kg, ad, M):
    if ad not in ('ev_a', 'ev_b', 'ev_c', 'kule_b', 'blok_b'): return
    t = next((v[0] for a, v in M.items() if 'roof_tile' in a), (.63, .07, .04)); r = next((v[0] for a, v in M.items() if 'roof_rib' in a), (.37, .04, .02))
    if ad == 'ev_a':
        z = 6.1; N, W = (-1.6, 1.5, -.1, 7.6), (1.5, 7.5, -.2, 7.5)
        for q in (g, kg): kes(q, z - .03, dis(N, W))
        for q, re, ly in ((g, C['beton'], BET), (kg, (1, 1, 1), 0)): kt(q, ((N[0] + W[1]) / 2, 3.7, z - .08), (W[1] - N[0], 7.8, .2), re, ly)
        P = dk(*N); parapet(g, kg, P, z, .5); Q = dk(*W); sacak(g, kg, Q, z + .12, t, r); parapet(g, kg, Q, z, .22); tel(g, kg, ic(Q, .1), z + .3); depo(g, kg, 0, 5., z, .95, 1.5); baca(g, kg, -.9, 1.6, z); kapi_evi(g, kg, 5.9, 5.9, z); depo(g, kg, 3., 5.9, z, .7, 1.15); dongu(g, kg, 2.6, 1.2, z); saksilar(g, kg, 5.4, .75, z, 3, 4)
        boru(g, [(7.66, 6.6, z - .5), (7.66, 6.6, .35), (7.66, 6.2, .3)], .11, C['metal']); boru(g, [(1.75, -.36, z - .4), (1.75, -.36, 3.5), (1.3, -.36, 3.2), (1.3, -.16, 3.1), (1.3, -.16, .4)], .1, C['metal'])
    elif ad == 'ev_b':
        z = 6.; W = (-2., 4.2, 0., 10.); TX, TY, TR = 3.8, .6, 1.6; TZ = 7.7; kule = lambda f: all(math.hypot(v.co.x - TX, v.co.y - TY) < TR + .16 for v in f.verts) and max(v.co.z for v in f.verts) > z - .05
        for q in (g, kg):
            gv = [f for f in q.faces if kule(f)]; ID = set(gv); kes(q, z - .03, lambda x, y: min(dis(W)(x, y), math.hypot(x - TX, y - TY) - TR), lambda f: f in ID and f.is_valid)
            F = [f for f in q.faces if f.calc_center_median().z > z - .02]; bmesh.ops.bisect_plane(q, geom=list({v for f in F for v in f.verts}) + list({e for f in F for e in f.edges}) + F, plane_co=(0, 0, TZ), plane_no=(0, 0, 1), clear_outer=True)
        for q, re, ly in ((g, C['beton'], BET), (kg, (1, 1, 1), 0)): kt(q, (1.1, 5., z - .08), (6.2, 10., .2), re, ly)
        Q = dk(*W); sacak(g, kg, Q, z + .12, t, r); parapet(g, kg, Q, z, .22); tel(g, kg, ic(Q, .1), z + .3)
        sil_(g, TX, TY, TZ - .1, TZ + .02, TR + .02, C['beton'], BET, 20); sil_(kg, TX, TY, z, TZ + .02, TR + .02, (1, 1, 1), 0, 16); [kt(q, (TX + (TR - .06) * math.cos(a), TY + (TR - .06) * math.sin(a), TZ + .2), (.16, 6.283 * TR / 20 + .03, .42), c, l, Matrix.Rotation(a, 3, 'Z')) for a in [(i + .5) * 6.28318 / 20 for i in range(20)] for q, c, l in ((g, C['siva'], SIVA), (kg, (1, 1, 1), 0))]
        Y = [(TX + (TR + .02) * math.cos(i * 6.28318 / 20), TY + (TR + .02) * math.sin(i * 6.28318 / 20)) for i in range(20)]
        for i in range(20):      # kulenin kucuk kiremit etegi
            a, b = Y[i], Y[(i + 1) % 20]; o = lambda p, q: V((TX + (p[0] - TX) * q, TY + (p[1] - TY) * q, 0)); m = V((a[0] + b[0] - 2 * TX, a[1] + b[1] - 2 * TY, 0)); T4 = [o(a, 1.4) + V((0, 0, TZ - .45)), o(b, 1.4) + V((0, 0, TZ - .45)), V((*b, TZ - .08)), V((*a, TZ - .08))]; yuz(g, T4, t, KIR, m + V((0, 0, 3)), 1., [(i * .33, 0), (i * .33 + .33, 0), (i * .33 + .3, .4), (i * .33, .4)]); yuz(g, [p - V((0, 0, .09)) for p in T4], C['ahs'], AHS, (0, 0, -1)); yuz(g, [T4[0] - V((0, 0, .09)), T4[1] - V((0, 0, .09)), T4[1], T4[0]], tuple(v * .7 for v in t), KIR, m, 1.); yuz(kg, T4, (1, 1, 1), 0, m + V((0, 0, 3)))
        depo(g, kg, 2.6, 8.2, z, 1.1, 1.9); kapi_evi(g, kg, -.6, 7.7, z); baca(g, kg, 3.3, 5.2, z, 1.2); camasir(g, kg, (-1.2, 2.2), (-1.2, 5.4), z); dongu(g, kg, 1.2, 1., z); boru(g, [(4.36, 9.4, z - .5), (4.36, 9.4, .3)], .12, C['metal'])
    elif ad == 'ev_c':
        z = 3.62; W = (-5.2, 5.2, .75, 9.05)
        for q in (g, kg): kes(q, z - .03, dis(W))
        for q, re, ly in ((g, C['beton'], BET), (kg, (1, 1, 1), 0)): kt(q, (0, 4.9, z - .08), (10.4, 8.3, .2), re, ly)
        Q = dk(*W); sacak(g, kg, Q, z + .12, t, r, .9, .4); parapet(g, kg, Q, z, .55); kapi_evi(g, kg, -3.4, 7.2, z); depo(g, kg, 3.6, 7.3, z, 1., 1.6); depo(g, kg, 1.5, 7.6, z, .65, 1.1); saksilar(g, kg, 3.2, 1.6, z, 4, 7); camasir(g, kg, (-3.6, 2.4), (.2, 2.4), z, 5); baca(g, kg, 2.35, 3.65, z, 1.); boru(g, [(5.32, 8.3, z - .4), (5.32, 8.3, .3)], .1, C['metal'])
    elif ad == 'blok_b':
        q = np.array([v.co for f in kg.faces for v in f.verts]); z0 = 9.6; u = q[(q[:, 2] > z0 + .3) & (q[:, 2] < z0 + 1.6)]; print('BLOK', u.min(0), u.max(0)); a, b = u.min(0), u.max(0); zt = blok_ust(q, z0, a, b); tel(g, kg, dk(a[0] + .12, b[0] - .12, a[1] + .12, b[1] - .12), zt, .85)
    elif ad == 'kule_b':
        q = np.array([v.co for f in kg.faces for v in f.verts]); u = q[q[:, 2] > 9.7]; c = (u.min(0) + u.max(0)) / 2; R = max(math.hypot(*(p[:2] - c[:2])) for p in u[:]) ; e = u[[math.hypot(*(p[:2] - c[:2])) > R - .35 for p in u]]; zt = e[:, 2].max(); print('KULE', c, R, zt); tel(g, kg, [(c[0] + (R - .13) * math.cos(i * 6.28318 / 18), c[1] + (R - .13) * math.sin(i * 6.28318 / 18)) for i in range(18)], zt - .02, .85)


def blok_ust(q, z0, a, b): e = q[((q[:, 0] < a[0] + .3) | (q[:, 0] > b[0] - .3)) & (q[:, 2] > z0 + .1) & (q[:, 2] < z0 + 1.6)]; return float(e[:, 2].max()) - .02
