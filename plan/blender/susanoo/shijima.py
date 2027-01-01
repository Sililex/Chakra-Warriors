"""shijima.py -- Shijima (sessizlik): Japon muhafız savaşçı ruhu, kaba taslak. bash kos2.sh shijima.py <1|2|3> <işler: on,yuz,oyun,kilic,kabza>
Levha, kumaş ve yüz ayrı ağlar; Blender yalnız veri geçişi (normal, kimlik+uv, konum) verir, boyama shijima_boya.py'de. Birim: 10 = boy."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import ruh_ciz as rc; from ruh_ciz import *
rc.OLC["vv"] = (.05, .05); rc.OLC["yer"] = (1 / 26, .5)
CIK = os.path.join(YON, "gecis"); os.makedirs(CIK, exist_ok=True)
BEDEN, LEVHA, KUMAS, SAC, YUZ, NAMLU, SAP, MADEN, KASK, GOZ, KEMIK, KIN = range(1, 13)
OBJ = []
def ag(P, F, kim, U=None, V=None):
    P = np.asarray(P, np.float32); F = np.asarray(F); N = np.zeros_like(P); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for j in range(F.shape[1]): np.add.at(N, F[:, j], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; n = len(P); o = blag("p%d" % len(OBJ), P, [F], N, {"isi": kim, "oyuk": 0 if U is None else np.asarray(U, np.float32), "tur": 0 if V is None else np.asarray(V, np.float32)}, 1.0); OBJ.append(o); return o
def izgara(fn, nu, nv, kim, kapali=False, uv=None):
    """fn(u,v)->3 ; u 0..1 enine, v 0..1 boyuna"""
    u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv); U, V = np.meshgrid(u, v); P = np.stack(np.broadcast_arrays(*fn(U, V)), -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing="ij"); a = (i * nu + j).ravel(); F = np.stack([a, a + 1, a + nu + 1, a + nu], 1); W = uv(U, V) if uv else (U, V); return ag(P, F, kim, np.broadcast_to(W[0], U.shape).ravel(), np.broadcast_to(W[1], U.shape).ravel())
def ys(a, b, x): return yumusak(a, b, x)
def sira(v, n, d):
    """üst üste binen levha sıraları: her sıra altta dışa çıkar"""
    q = v * n; return d * (q - np.floor(np.minimum(q, n - 1e-4)))
def egri(P, t): t = np.asarray(t); P = np.array(P, np.float32); return np.array([cr(list(P), float(x)) for x in t.ravel()], np.float32).reshape(t.shape + (3,))
def boru(P, R, kim, nu=40, nv=60, kiv=None, ov=1.0, on=(0, 0, 1)):
    """eğri boyunca kumaş / zırh kolu. R: yarıçaplar; kiv(ang, v)->yarıçap çarpanı; ov: derinlik oranı"""
    v = np.linspace(0, 1, nv); C = egri(P, v); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); on = np.asarray(on, np.float32); A = np.cross(T, on); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-6; B = np.cross(A, T); r = np.array([cr(list(R), x) for x in v])
    def fn(U, V):
        a = U * 2 * math.pi; i = np.round(V * (nv - 1)).astype(int); rr = r[i] * (kiv(a, V) if kiv else 1); q = C[i] + A[i] * (np.cos(a) * rr)[..., None] + B[i] * (np.sin(a) * rr * ov)[..., None]; return q[..., 0], q[..., 1], q[..., 2]
    return izgara(fn, nu, nv, kim)
def ik(S, W, kutup, a=1.62, b=1.55):
    S, W = V3(*S), V3(*W); d = W - S; L = min(np.linalg.norm(d), a + b - .02); u = nrm(d); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - x * x)); k = nrm(kutup); k = nrm(k - u * (k @ u)); return S + u * x + k * h
# ------------------------------------------------------------------ beden
def hakama(genis_, ruzgar, etek=.05, tohum=0, uzun=0.):
    rg = np.random.default_rng(tohum); kat = np.sort(np.concatenate([np.linspace(0, 2 * np.pi, 13)[:-1] + rg.normal(size=12) * .13])); am = rg.uniform(.6, 1.35, 12)
    def fn(U, V):
        a = U * 2 * np.pi; k = 0
        for c, m in zip(kat, am): d = (a - c + np.pi) % (2 * np.pi) - np.pi; k = k + m * np.where(d < 0, np.exp(-(d / .26) ** 2), np.exp(-(d / .05) ** 2))   # keskin kırmalı pli: bir yanı dik, bir yanı yatık
        t = V; R = .86 + (genis_ - .86) * (t ** 1.05); Z = .62 + (genis_ * .62 - .62) * t; iki = -.16 * t * np.exp(-((np.cos(a)) / .22) ** 2) * (np.sin(a) > 0)   # iki bacak arası çökük
        rr = 1 + (.03 + .13 * t) * (k - .55) + iki; dal = .05 * t * t * np.sin(a * 5 + 1.3); x = np.cos(a) * R * (rr + dal) + ruzgar * t ** 2.2 + .10 * t * np.sin(3 * t); z = np.sin(a) * Z * (rr + dal); y = 5.75 - (5.75 - etek + uzun * np.exp(-((a - 4.7) / .9) ** 2)) * t + .10 * t * k
        return x, y, z
    izgara(fn, 420, 120, KUMAS)
def etek_zirh(n, sat, boy_, aci=1.0, ek=.0):
    """kusazuri: bele asılı, aralıklı levha grupları"""
    for i in range(n):
        c = (i + .5) / n * 2 * math.pi + math.pi / 2; g = math.pi / n * .86; by = boy_ * (1.0 + .06 * math.cos(c - math.pi / 2))
        def fn(U, V, c=c, g=g, by=by): a = c + (U - .5) * 2 * g * (1 + .10 * V); r = .93 + (.80 * aci) * V ** .9 + sira(V, sat, .07) - .05 * (2 * U - 1) ** 2; return np.cos(a) * r, 5.85 - by * V, np.sin(a) * (r * .74 + .06)
        izgara(fn, 30, sat * 14, LEVHA, uv=lambda U, V: (U * 9, V * sat))
def govde(sat=9, gog=1.0):
    def R(V): return .80 + .34 * gog * ys(.05, .66, V) - .10 * ys(.80, 1, V)
    def fn(U, V): a = U * 2 * np.pi; r = R(V); s = sira(1 - V, sat, .05); return np.cos(a) * (r + s), 5.65 + 2.12 * V - .30 * ys(.8, 1, V) * np.abs(np.cos(a)) ** 3, np.sin(a) * (r * .68 + s) - .10 * ys(.75, 1, V) * np.sin(a)
    izgara(fn, 120, sat * 14, LEVHA, uv=lambda U, V: (U * 40, (1 - V) * sat))
    A = Alan((-2, 7, -1.4), (2, 9.4, 1.6), .035)
    A.yol([(0, 7.6, -.12), (0, 8.3, -.02), (0, 8.9, .12)], [.55, .33, .30], .1)
    A.elp((0, 7.35, -.08), (1.02, 1.0, .50), .2)
    for sx in (1, -1): A.yol([(sx * .15, 8.42, -.15), (sx * .75, 8.22, -.12), (sx * 1.35, 7.95, -.06)], [.36, .36, .40], .15)
    OBJ.append(agla(A, A.f, "omuz", 1.0, {"isi": float(BEDEN)}))
    for sx in (1, -1):   # yaka: iki kat, V kapanan kumaş
        for k in range(2):
            P = [(sx * .20, 8.72, -.36), (sx * (.44 + .07 * k), 8.50, .06), (sx * (.36 + .10 * k), 8.08, .52 - .03 * k), (sx * (-.06 + .12 * k), 7.55, .78 - .03 * k)]
            def fn(U, V, P=P, k=k): C = egri(P, V); w = (U - .5) * (.30 + .06 * k); return C[..., 0] + w * sx * .85, C[..., 1] - w * .30, C[..., 2] + .05 * np.sin(U * np.pi) - .05 * k
            izgara(fn, 8, 40, KUMAS)
    for sx in (1, -1):   # omuz askısı
        def fn(U, V): a = V * 1.75 - .25; return sx * (.86 + .04 * V) + (U - .5) * .26, 7.62 + .74 * np.cos(np.clip(a, -.25, 1.5)) ** .8, -.10 + .80 * np.sin(np.clip(a, -.25, 1.5)) + .03 * np.sin(U * np.pi)
        izgara(fn, 8, 30, MADEN)
    boru([(math.cos(a) * .98, 5.80 + .03 * math.sin(a * 2), math.sin(a) * .74) for a in np.linspace(0, 2 * math.pi, 25)], [.11] * 25, KUMAS, 14, 120, on=(0, 1, 0))   # bel bağı
    for x, dx, L in ((-.10, -.16, 1.5), (.10, .12, 1.15)): boru([(x, 5.8, .86), (x + dx * .6, 5.8 - L * .4, 1.18), (x + dx * 1.4, 5.8 - L, 1.45)], [.07, .06, .045], KUMAS, 10, 30)
def sode(sx, en, boy_, sat, on=.42, yer=(1.70, 8.24, -.16), acil=.42):
    """omuzdan asılan geniş dikdörtgen levha; hafif bombeli, alta doğru açılır"""
    n = nrm((sx * .80, 0, on)); t = nrm(np.cross(V3(0, 1, 0), n)); c = V3(sx * yer[0], yer[1], yer[2])
    def fn(U, V): w = (U - .5) * en * (1 + .10 * V); b = .16 * (1 - (2 * U - 1) ** 2) + acil * V ** 1.1 + sira(V, sat, .07) + .30; q = [c[i] + t[i] * w + n[i] * b for i in range(3)]; return q[0], q[1] - boy_ * V - .06 * (2 * U - 1) ** 2, q[2]
    izgara(fn, 40, sat * 14, LEVHA, uv=lambda U, V: (U * 13, V * sat))
    def ust(U, V): w = (U - .5) * en * 1.0; b = .30 + .16 * (1 - (2 * U - 1) ** 2) + .02; g = c - V3(sx * .55, -.10, 0); q = [g[i] * (1 - V) + (c[i] + n[i] * b) * V + t[i] * w * (.45 + .55 * V) for i in range(3)]; return q[0], q[1] + .14 * np.sin(V * np.pi), q[2]
    izgara(ust, 24, 14, LEVHA, uv=lambda U, V: (U * 1, V * .8))
def kol_giy(S, E, W, sarkma, sx, kote=True, gen=.46):
    """gömlek kolu + ön kol koruması"""
    S, E, W = V3(*S), V3(*E), V3(*W); f = W - E
    def kiv(a, V): return 1 + .07 * np.sin(a * 3 + V * 9) * np.sin(V * 3.1) + .05 * np.sin(a * 5 - V * 14) + sarkma * ys(.35, .95, V) * np.maximum(0, -np.sin(a)) ** 1.2
    boru([S, S * .5 + E * .5 + V3(sx * .05, 0, -.03), E, E + f * (.52 if kote else .80)], [.44, gen, gen * .95, gen * (.62 if kote else 1.15)], KUMAS, 48, 80, kiv, on=(0, 1, .01))
    boru([E + f * .22, E + f * .55, E + f * .97], [.36, .31, .23], LEVHA if kote else BEDEN, 36, 60, (lambda a, V: 1 + sira(V, 5, .08)) if kote else None, on=(0, 1, .01))
def eller(W, f, sapyon, n_, sx, boy_=.62):
    """yumruk kabzayı sarar; W bilek"""
    A = Alan(V3(*W) - 1.5, V3(*W) + 1.5, .018); el(A, W, f, n_, sx, boy_, (72, 84, 60), .02, (48, 50), k=.03, sivri=False, ince=.92); OBJ.append(agla(A, A.f, "el", 1.0, {"isi": float(BEDEN)}))
def tut(G, d, onkol, sx):
    """kabza noktası G, kabza yönü d, ön kol geliş yönü -> bilek yeri, avuç yönü, avuç normali"""
    a = nrm(onkol); a = nrm(a - d * (a @ d) * .8); n = nrm(np.cross(d, a)) * (1 if sx < 0 else -1); a2 = nrm(a - d * (a @ d)); return V3(*G) - a2 * .52 - n * .22, a2, n
# ------------------------------------------------------------------ kılıç: Shizumori (ōdachi)
def kilic(G, d, e, Ln=7.4, Ls=2.15, ince=1.0):
    """G: tsuba merkezi, d: uca doğru, e: kesen kenar yönü. sırta doğru hafif eğri (torii-zori), shinogi-zukuri kesit"""
    d = nrm(d); e = nrm(e - d * (e @ d)); t = np.cross(d, e); N = 260; so = .25; g0 = .215 * ince; P, U, V = [], [], []
    def orta(s): v = s / Ln; return V3(*G) + d * s - e * (so * (4 * v * (v - 1) + 1) - so) * 1.0 * (1) if False else V3(*G) + d * s + e * so * 4 * v * (1 - v)   # uçlar sırta döner: orta kenara doğru taşar
    for i in range(N + 1):
        v = i / N; s = Ln * v; w = g0 * (1 - .30 * v); uc = max(0, (v - .87) / .13); th = .062 * ince * (1 - .35 * v) * (1 - .55 * uc); c = orta(s); ke, si = w * (1 - uc ** 1.9 * 1.0) - w * uc ** 1.9 * .98, -w
        for a, b, u in ((ke, 0, 0), (ke * .42 + si * .58 if uc == 0 else ke * (.42) + si * .58, th, .60), (si, th * .72, .97), (si, -th * .72, 1.0), (ke * .42 + si * .58, -th, .60)): P.append(c + e * a + t * b); U.append(u); V.append(v)
    P = np.array(P); F = [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(N) for j in range(5)]; f = np.array(F); Q = P[f].reshape(-1, 3); ag(Q, np.arange(len(Q)).reshape(-1, 4), NAMLU, np.array(U)[f].ravel(), np.array(V)[f].ravel())
    def kesit(s0, s1, r0, r1, kim, m=48, n=60, oval=.74, bel=0., uv=None):
        def fn(A_, V_): a = A_ * 2 * np.pi; r = (r0 + (r1 - r0) * V_) * (1 - bel * np.sin(np.pi * V_)); s = s0 + (s1 - s0) * V_; q = [G[i] + d[i] * s + e[i] * (np.cos(a) * r + .035 * (s / Ls) ** 2 * -1) + t[i] * np.sin(a) * r * oval for i in range(3)]; return q
        izgara(fn, m, n, kim, uv=uv)
    kesit(-.10, .20, g0 * 1.12, g0 * 1.02, MADEN, oval=.42)   # habaki
    kesit(-Ls, -.13, .172, .178, SAP, oval=.70, bel=.07, uv=lambda U_, V_: (U_ * 2, V_ * 15)); kesit(-Ls - .10, -Ls + .10, .185, .19, MADEN, oval=.72); kesit(-.24, -.10, .20, .205, MADEN, oval=.72)
    ka = V3(*G) - d * (Ls + .10) - e * .038; izgara(lambda A_, V_: [ka[i] - d[i] * .07 * np.cos(V_ * 1.57) + (e[i] * np.cos(A_ * 6.2832) + t[i] * np.sin(A_ * 6.2832) * .72) * .185 * np.sin(V_ * 1.57) for i in range(3)], 30, 8, MADEN)
    # tsuba: "durgun su halkası" -- dıştan açık iki yay boşluk ve merkez dışı ikinci halka
    M = 1500; K = 220; R = .50; ac = lambda a, r: ((np.abs(r - .76 - .05 * np.cos(a - .6)) < .085) & (np.cos(a - .6) > -.72)) | ((np.abs(r - .545) < .045) & (np.cos(a + 2.2) > .10))
    for yz in (1, -1):
        r_ = np.linspace(.30, 1, K + 1); a_ = np.linspace(0, 2 * np.pi, M + 1); A2, R2 = np.meshgrid(a_, r_); ry = R * R2 * (1 + .035 * np.cos(4 * A2)); kal = .030 + .016 * (R2 > .93); P = np.stack([G[i] - d[i] * .06 + d[i] * yz * kal + (e[i] * np.cos(A2) + t[i] * np.sin(A2)) * ry for i in range(3)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(K), np.arange(M), indexing="ij"); am = (a_[j] + a_[j + 1]) / 2; rm = (r_[i] + r_[i + 1]) / 2; k = ~ac(am, rm); q = (i * (M + 1) + j)[k]; ag(P, np.stack([q, q + 1, q + M + 2, q + M + 1], 1), MADEN)
    izgara(lambda A_, V_: [G[i] - d[i] * .06 + d[i] * (V_ - .5) * .09 + (e[i] * np.cos(A_ * 6.2832) + t[i] * np.sin(A_ * 6.2832)) * R * (1 + .035 * np.cos(4 * A_ * 6.2832)) for i in range(3)], 145, 3, MADEN)
def kin(G, d, L=7.6): boru([V3(*G) + nrm(d) * L * u + V3(0, .30 * 4 * u * (1 - u) * -1, 0) for u in np.linspace(0, 1, 7)], [.20, .20, .19, .185, .18, .175, .16], KIN, 24, 80, ov=.7, on=(1, 0, .01))
# ------------------------------------------------------------------ yüz ve başlık (yerel birim -> .62)
BH = .66
def yuz(tip, HB, R):
    """ahşap maske gibi dingin yüz: dar yarık göz, kapalı ağız. 1 pürüzsüz, 2 yaşlı ve ağır, 3 uzun ve ince"""
    A = Alan((-1, -1.45, -1.1), (1, 1.25, 1.2), .014); gx, uz = {1: (.60, 1.0), 2: (.66, .98), 3: (.55, 1.10)}[tip]
    A.elp((0, .30, -.10), (gx * 1.04, .80, .82), .1); A.elp((0, -.26 * uz, .08), (gx * .92, .74 * uz, .62), .22); A.elp((0, -.86 * uz, .30), (.20 if tip != 2 else .26, .17, .25), .30)
    for sx in (1, -1):
        A.elp((sx * gx * .56, -.17, .36), (.24, .15, .22), .30)   # elmacık: yüzle bütün
        A.yol([(sx * .10, .185, .72), (sx * .28, .225, .69), (sx * .47, .19, .50)], [.020, .030, .012], .16)   # kaş kemiği yalnız bir kırım
        A.elp((sx * .275, .055, .84), (.20, .075, .20), .10, "-", x=(1, sx * .05, -.45 * sx)); A.elp((sx * .275, .018, .585), (.185, .080, .135), .05, x=(1, sx * .03, -.42 * sx))
        A.yol([(sx * .13, -.028, .765), (sx * .28, -.016, .745), (sx * .41, .012, .635)], [.010, .024, .004], .012, "-")
        A.elp((sx * .065, -.335, .78), (.040, .034, .06), .06); A.elp((sx * .050, -.375, .84), (.020, .012, .04), .01, "-")
        if tip == 2: A.yol([(sx * .13, -.32, .80), (sx * .22, -.46, .72), (sx * .27, -.66, .62)], [.006, .014, .004], .09, "-"); A.elp((sx * .46, -.50, .44), (.10, .22, .14), .22, "-"); A.yol([(sx * .13, -.115, .78), (sx * .27, -.14, .73), (sx * .38, -.10, .60)], [.004, .009, .003], .05, "-")
        if tip == 3: A.elp((sx * .46, -.48, .42), (.08, .28, .12), .20, "-")
    A.yol([(0, .22, .69), (0, -.05, .78), (0, -.27, .855), (0, -.345, .84)], [.030, .034, .050, .045], .10)   # burun sırtı düz
    ay = -.575 * uz; A.elp((0, ay + .035, .60), (.16, .040, .125), .09); A.elp((0, ay - .045, .595), (.13, .042, .125), .09); A.yol([(-.17, ay - .010, .64), (-.09, ay + .002, .715), (0, ay - .003, .735), (.09, ay + .002, .715), (.17, ay - .010, .64)], [.004, .008, .009, .008, .004], .02, "-")
    if tip == 2: A.yol([(-.025, .28, .74), (-.03, .40, .72)], [.006, .002], .04, "-"); A.yol([(.025, .28, .74), (.03, .40, .72)], [.006, .002], .04, "-")
    o = agla(A, A.f, "yuz", 1.0, {"isi": float(YUZ)}); koy(o, HB, R); OBJ.append(o)
    E = Alan((-1, -.3, .2), (1, .3, 1), .010)
    for sx in (1, -1): E.yol([(sx * .15, -.032, .715), (sx * .28, -.020, .705), (sx * .41, .012, .58)], [.010, .024, .008], .005)
    o = agla(E, E.f, "goz", 1.0, {"isi": float(GOZ)}); koy(o, HB, R); OBJ.append(o)
def koy(o, HB, R):
    n = len(o.data.vertices); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], np.float32); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", v); w = (C @ ((R @ (C.T @ v.reshape(-1, 3).T)) * BH + V3(*HB)[:, None])).T; o.data.vertices.foreach_set("co", w.astype(np.float32).ravel()); a = o.data.attributes["nn"]; a.data.foreach_get("vector", v); a.data.foreach_set("vector", (C @ R @ C.T @ v.reshape(-1, 3).T).T.astype(np.float32).ravel()); o.data.update()
def yerel(fn, HB, R):
    def g(U, V): q = np.stack(np.broadcast_arrays(*fn(U, V)), -1); q = q @ R.T * BH + V3(*HB); return q[..., 0], q[..., 1], q[..., 2]
    return g
def donus(y, x, z=0):
    r = lambda ax, d: np.array(Matrix.Rotation(math.radians(d), 3, ax), np.float32); return r("Y", y) @ r("X", x) @ r("Z", z)
def bas1(HB, R):
    """ortadan ayrılmış, dümdüz inen uzun saç; alında ince demir bant"""
    for sx in (1, -1):
        for k, (a0, a1, L, dis) in enumerate(((.02, .52, 3.3, .20), (.40, 1.15, 4.3, .34), (1.0, 2.0, 4.9, .30), (1.8, 3.14, 5.2, .10))):
            def fn(U, V, a0=a0, a1=a1, L=L, dis=dis):
                a = a0 + (a1 - a0) * U; te = ys(0, .26, V); x = np.sin(a) * (.74 + .03 * np.sin(U * 40)) * np.sin(te * 1.57) ** .8; z = np.cos(a) * .82 * np.sin(te * 1.57) - .06; y = .36 + .84 * np.cos(te * 1.57); as_ = np.maximum(0, V - .26) / .74; dus = as_ * L; tel = .03 * np.sin(U * 31 + as_ * 5) + .02 * np.sin(U * 67); inc = 1 - .75 * as_ ** 3; x = x * (1 + .16 * as_) + (dis * as_ ** 1.3 + (U - .5) * .1) * 1 + tel; x = x + (.44 * ys(.06, .36, V)) * np.clip((1.05 - a) / .8, 0, 1); z = z + tel - .30 * as_ * (a > .9) + .10 * as_ * (a < .9); return sx * x, y - dus - .25 * np.sin(U * 23) ** 2 * as_ ** 3, z * (1)
            izgara(yerel(fn, HB, R), 90, 90, SAC)
    izgara(yerel(lambda U, V: (np.sin((U - .5) * 2.6) * .735, .44 + .13 * V + .05 * np.cos((U - .5) * 2.6), np.cos((U - .5) * 2.6) * .87 - .06 + .02 * np.sin(V * np.pi)), HB, R), 50, 8, MADEN)
def bas2(HB, R):
    """alçak, geniş miğfer; üç kat ense siperi yanlara açılır; tepe süsü yok, yalnız alında ince dikey çizgi levha"""
    izgara(yerel(lambda U, V: (np.cos(U * 6.2832) * .90 * np.sin(V * 1.57) ** .8, .44 + .66 * np.cos(V * 1.57), np.sin(U * 6.2832) * 1.0 * np.sin(V * 1.57) ** .8 - .06), HB, R), 120, 30, KASK, uv=lambda U, V: (U * 24, V))
    izgara(yerel(lambda U, V: (np.sin((U - .5) * 2.5) * (.90 + .34 * V), .46 - .16 * V - .10 * V * np.sin((U - .5) * 2.5) ** 2, np.cos((U - .5) * 2.5) * (.96 + .34 * V) - .06), HB, R), 60, 10, KASK, uv=lambda U, V: (U * 1, V))   # siper
    def shi(U, V): a = (U - .5) * 4.05 + np.pi; r = .92 + .78 * V + sira(V, 4, .07); return np.sin(a) * r * 1.03, .44 - 1.0 * V - .10 * V * np.cos((U - .5) * 4.05), np.cos(a) * r - .06
    izgara(yerel(shi, HB, R), 120, 56, LEVHA, uv=lambda U, V: (U * 34, V * 4))
    for sx in (1, -1): izgara(yerel(lambda U, V: (sx * (.93 + .42 * V + .05 * np.sin(U * np.pi)), .42 - .46 * (1 - U) * (1 - .25 * V) + .06 * V, .40 + .10 * V + .16 * (1 - U)), HB, R), 12, 14, KASK)   # yana dönük kanat
    boru([V3(*HB) + R @ V3(0, .44 + .68 * math.cos(q), .98 * math.sin(q) - .06) * BH for q in (1.5, 1.1, .6, 0, -.6, -1.2)], [.012, .020, .024, .024, .02, .01], KASK, 10, 40)
    for sx in (1, -1): boru([V3(*HB) + R @ V3(*q) * BH for q in ((sx * .72, -.02, .34), (sx * .60, -.60, .42), (sx * .24, -1.06, .56), (0, -1.14, .60))], [.035] * 4, KUMAS, 10, 30)
def bas3(HB, R):
    """uzun, hafif geriye yatık tören başlığı; iki yanda ince bağ; saç ensede toplu"""
    izgara(yerel(lambda U, V: (np.cos(U * 6.2832) * (.66 * (1 - V) ** .35 + .0) * (1 - .30 * V), .38 + 1.95 * V + .05 * np.sin(U * 6.28), np.sin(U * 6.2832) * (.90 * (1 - V) ** .42) - .10 - .62 * V * V + .10 * V * np.sin(V * 9)), HB, R), 90, 60, KUMAS)
    izgara(yerel(lambda U, V: (np.cos(U * 6.2832) * (.69), .36 + .17 * V, np.sin(U * 6.2832) * .94 - .10), HB, R), 90, 6, MADEN)
    for sx in (1, -1): boru([V3(*HB) + R @ V3(*q) * BH for q in ((sx * .68, .40, .06), (sx * .66, -.30, .26), (sx * .36, -1.02, .50), (sx * .06, -1.22, .58), (sx * .10, -2.3, .85), (sx * .16, -3.2, .95))], [.032] * 6, KUMAS, 10, 60)
    for sx in (1, -1): izgara(yerel(lambda U, V: (sx * (.60 + .10 * np.sin(U * 9) * .3 + .10 * V), .34 - .95 * V, .34 - .5 * U + .02 * np.sin(U * 30)), HB, R), 20, 20, SAC)
    boru([V3(*HB) + R @ V3(*q) * BH for q in ((0, .1, -.85), (0, -.8, -1.0), (.3, -2.6, -1.1), (.9, -4.6, -1.0))], [.26, .22, .30, .05], SAC, 30, 60, lambda a, V: 1 + .10 * np.sin(a * 9))
def kaburga():
    A = Alan((-1.3, 5.6, -.8), (1.3, 8.4, .9), .03); A.yol([(0, 5.7, -.3), (0, 7, -.42), (0, 8.3, -.3)], [.09] * 3, .03)
    for sx in (1, -1):
        for k in range(6): y = 8.05 - .30 * k; w = .80 + .10 * math.sin(.6 * k); A.yol([(0, y, -.42), (sx * w * .8, y - .02, -.36), (sx * w, y - .22, .10), (sx * w * .62, y - .42, .52), (sx * .10, y - .40, .60)], [.03, .045, .045, .04, .02], .02)
    return agla(A, A.f, "kaburga", 1.0, {"isi": float(KEMIK)})
def kur(tip):
    HB, R = ((0, 9.28, .24), donus(-4, 7)) if tip != 2 else ((0, 9.22, .30), donus(0, 11)); yuz(tip, HB, R); (bas1, bas2, bas3)[tip - 1](HB, R)
    SR, SL = V3(-1.22, 8.0, -.02), V3(1.22, 8.0, -.02)
    if tip == 1:     # hassō: kılıç sağ omuz yanında dik
        hakama(1.95, .22, tohum=3); etek_zirh(7, 5, 1.95); govde(); sode(-1, 1.65, 2.1, 6); sode(1, 1.65, 2.1, 6); d = nrm((-.34, .93, -.16)); e = nrm((-.86, -.20, .55)); G = V3(-1.24, 8.36, 1.02); GR, GL = G - d * .52, G - d * 1.78
    elif tip == 2:   # gedan: kabza göbekte, uç aşağıda
        hakama(2.20, .0, tohum=8); etek_zirh(5, 5, 2.3, 1.18); govde(8, 1.1); sode(-1, 1.95, 2.45, 7, .55, (1.80, 8.28, -.16), .55); sode(1, 1.95, 2.45, 7, .55, (1.80, 8.28, -.16), .55); d = nrm((-.40, -.80, .34)); e = nrm((-.88, -.10, .30)); G = V3(-.42, 5.55, 1.62); GR, GL = G - d * .50, G - d * 1.75
    else:            # kınından çıkmış, tek elde yanda duran kılıç
        hakama(2.05, -.30, tohum=15); etek_zirh(7, 3, 1.15, .9); govde(); sode(1, 1.70, 2.2, 6, yer=(1.84, 8.22, -.2)); d = nrm((-.40, -.89, .22)); e = nrm((-.90, .36, .10)); G = V3(-2.35, 4.85, .85); GR, GL = G - d * .50, None
    kilic(G, d, e)
    for S, Gx, sx in ((SR, GR, -1), (SL, GL, 1)):
        if Gx is None: W = V3(1.15, 5.95, .95); E = ik(S, W, (.15, -.8, .15)); kol_giy(S, E, W, .0, sx, True); eller(W, nrm((-.75, -.35, .45)), None, nrm((-.3, -.3, -.9)), -1); kin((.95, 5.75, .85), (.62, -.42, -.75), 6.6); continue
        E = ik(S, Gx, (sx * (-.35 if tip == 2 else .02), -1, .42) if tip != 3 else (sx, -.1, -.4)); W, a, n = tut(Gx, d, V3(*Gx) - E, sx); E = ik(S, W, (sx * (-.35 if tip == 2 else .02), -1, .42) if tip != 3 else (sx, -.1, -.4)); genis_kol = tip == 3; kol_giy(S, E, W, 1.6 if genis_kol else .25, sx, not genis_kol, .50 if genis_kol else .46); eller(W, a, d, n, sx)
def cek(ad, yer, bak, fov, res, ek=()):
    kamera(yer, bak, fov, res); d = veri(OBJ, OBJ + list(ek)); D = dict(n=d["n"].astype(np.float16), v=d["v"].astype(np.float32), p=d["p"].astype(np.float32), m=d["m"], kam=np.array(yer, np.float32))
    if ek: D["kem"] = gecis(list(ek), OBJ + list(ek), "nn")[..., 3] > .5
    np.savez(os.path.join(CIK, ad + ".npz"), **D); print(ad, flush=True)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; tip = int(a[0]); isler = a[1].split(","); temizle()
    if tip == 0: kilic(V3(0, 0, 0), V3(1, 0, 0), V3(0, -1, 0)); cek("kilic", (2.75, -30, .02), (2.75, 0, -.05), 19.4, (2400, 420)); cek("kabza", (-4.3, -4.6, 1.2), (-.75, 0, -.03), 27, (2400, 1150)); sys.exit()
    kur(tip); kem = kaburga(); (hy, hb) = ((9.28, .24) if tip != 2 else (9.22, .30))
    if "on" in isler: cek("on%d" % tip, (0, -46, 6.2), ((-.6, -.2, -.85)[tip - 1], 0, 7.6 if tip == 1 else 5.6), (20, 16.5, 17.5)[tip - 1], (1100, 1500), [kem])
    if "yuz" in isler: cek("yuz%d" % tip, (-1.1, -9.5, 8.95), (0, -.2, 9.18), 15.5, (1100, 1100), [kem])
    if "oyun" in isler: cek("oyun%d" % tip, (0, -27, 4.3), (0, 0, 6.6), 35.6, (1600, 1600), [kem])
