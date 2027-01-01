"""Kumogasumi — kullanıcının kendi görseli (0103d772). Kolsuz koyu, dik yakalı üst (ortada beyaz çizgi); sağ omuzdan sırta inen, etekleri bulut dilimli
kat kat gri pelerin, astarı gök mavisi, omuzda boş metal plaka; petrol mavisi kuşak, yan çanta, koyu bol şalvar, beyaz ön kol ve baldır sargısı, altın halka bilezikler"""
from ai_kit import *
KOY, KOY_A, KOY_G = H("24222f"), H("32303f"), H("16151e"); BEYAZ = H("dcdce0"); PET, PET_A, PET_G = H("1f5a62"), H("2f727a"), H("143e45"); GRI = H("322f37"); ALT = H("d2a02c"); G1, G2, G3, G4 = H("3c3c43"), H("7a7c86"), H("a2a4ae"), H("6a6c76"); MAVI = H("4796c8"); LEV = H("a9acb4"); KOYU = R(.082, .076, .084)


def pelerin(G, U):
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; hi = T.P.ad.index; na, ns = 120, 60; dg = np.linspace(-34, -226, na); a = np.radians(dg); t = np.linspace(0, 1, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.tile(R(0, 0, nz), (na, 1)); Yt = T.Y; Yp = G.pant[3]
    yan = np.exp(-((dg + 90) / 42) ** 2); Rm = (.112 + .068 * yan) * o; Rm[dg < -150] = np.maximum(Rm[dg < -150], .118 * o); Rm = gf(Rm, 6, mode="nearest"); L = (.115 + .80 * ss(.34, .54, t)) * o; yt = (ny - .006 * o) - .030 * o * yan; al = ny - .075 * o - .030 * o * yan
    s = np.linspace(0, 1, ns); kub = np.pi / 2 * np.minimum(s / .22, 1); P = O[:, None] + D[:, None] * ((.052 * o + (Rm[:, None] - .052 * o) * np.sin(kub)) + (.095 * o * ss(.22, 1, s) + .015 * o * np.sin(a * 13)[:, None] * ss(.2, 1, s)) * ss(.31, .55, t)[:, None])[..., None]; P[..., 1] = al[:, None] + (yt - al)[:, None] * np.cos(kub) - (L[:, None] - .06 * o) * np.maximum(s - .22, 0) / .78
    for it in range(6):
        for q, pay in ((U.Yg, .012), (Yt, .012), (Yp, .016)):
            Q = P.reshape(-1, 3); d, fi, w = q.isaretli(Q, 8); n = nrm(q.al(q.n, fi, w)); it_ = np.maximum(pay * o - d, 0) * (d > -.07 * o); P = (Q + n * it_[:, None]).reshape(P.shape)
        P = np.stack([gf(gf(P[..., k], 1.4, axis=0, mode="nearest"), 1.0, axis=1, mode="nearest") for k in range(3)], 2)
    WB = lambda ad: np.eye(T.W.shape[1])[hi(ad)]; gk = "UpperChest" if "UpperChest" in T.P.ad else "Chest"
    def wt(Q): w = Y.agirlik_kop(T, Q, T.v, T.W); g = WB(gk); kw = w[:, G.kolI].sum(1, keepdims=True); w = w * (1 - .35 * (kw > .01)) + g * .35 * (kw > .01); k = ss(ny - .10 * o, ny - .20 * o, Q[:, 1])[:, None]; w = w * (1 - k) + g * k; h = ss(G.belY + .10 * o, G.belY - .04 * o, Q[:, 1])[:, None]; return w * (1 - h) + WB("Hips") * h
    fr = np.linalg.norm(np.diff(P, axis=1), axis=2); u = np.c_[np.zeros(na), np.cumsum(fr, 1)]; tb = u[:, -1:]
    dal = lambda n_, fz: np.abs(np.sin(np.pi * (t * n_ + fz))) ** .62; KAT = ((1.0, 0, G4, .0, 0, 0), (.80, .0060, G3, .040, 6, .0), (.60, .0120, G2, .040, 5.5, .5), (.38, .0185, G1, .038, 5, .2)); Nn = np.repeat(D, ns, 0).reshape(na, ns, 3)
    C1, C2 = np.gradient(P, axis=0), np.gradient(P, axis=1); Nn = nrm(np.cross(C1, C2).reshape(-1, 3)).reshape(P.shape); Nn = Nn * np.sign((Nn * (D[:, None] + UP * .4)).sum(2).mean())
    for fr_, pay, c, am, n_, fz in KAT:
        on = ss(.42, .26, t); fk = fr_ + ((1.0 if fr_ == .38 else .86) - fr_) * on; b = tb[:, 0] * fk - (0 if am == 0 else am * o * (1 - dal(n_, fz)) * ss(.0, .25, tb[:, 0] / o) * (1 - .8 * on)); b = np.maximum(b, .05 * o); g = np.linspace(0, 1, ns)[None] * b[:, None]; Q = np.stack([[np.interp(g[i], u[i], (P + Nn * pay * o)[i, :, k]) for k in range(3)] for i in range(na)]).transpose(0, 2, 1); kv = np.sin(a * 13)[:, None] * np.linspace(0, 1, ns)[None]; Wq = yumusak_w(Q, wt, 5); kaplama(G, "pelerin", Q, Nn.reshape(-1, 3), .0030 * o, ton3(c, c * 1.12, c * .80)(kv), MAVI if am == 0 else c * .7, Wq)
        if am: K_ = Q[:, -1]; boru(G, "pelkenar", K_, .0022 * o, c * .55, lambda p, V=Q.reshape(-1, 3), w=Wq(np.zeros((2 * na * ns, 3)))[:na * ns]: Y.agirlik_kop(T, p, V, w))
    G.hedef.update(pelerin=15000, pelkenar=2600)
    # omuz plakası (boş)
    i0, i1 = 4, 30; Ps = P[i0:i1:4, 4:18:2] + Nn[i0:i1:4, 4:18:2] * .0350 * o; m = Ps.reshape(-1, 3).mean(0); N = nrm(Nn[i0:i1, 4:18].reshape(-1, 3).mean(0)[None])[0]; X_ = nrm(np.cross(UP, N)[None])[0]; U_ = np.cross(N, X_); W0 = wt(m[None]); WL = lambda p: np.repeat(W0, len(p), 0); q = np.linspace(-1, 1, 11); r = np.linspace(-1, 1, 7); Q = m + X_ * (q[:, None, None] * .046 * o * (1 - .10 * r[None, :, None])) + U_ * (r[None, :, None] * .027 * o) - N * ((q[:, None, None] ** 2) * .010 * o); vv, ff = Y.levha(Q, .0045 * o); T.ekle("levha", vv, ff, LEV, WL(vv)); G.hedef["levha"] = 500
    for x in (-.86, .86):
        for y in (-.6, .6): kutu(G, "civi", m, X_, U_, N, x * .043, y * .027, -.0065, .0026, .0026, .0022, LEV * .5, WL, .001)


def ss_kumogasumi(G):
    temel(G, KOY_G, GRI, BEYAZ, pa=.52, yaka=.030); o, T = G.o, G.T; G.kol_sargi(BEYAZ, 1.24, 1.95, 8); salvar(G, GRI, pa=.52, prof=(.052, .055, .082, .100, .102, .098, .090, .080, .070), kir=KIR1); sandalet(G, KOYU, KOYU, ek=.0120)
    U = ust(G, "ust", KOY, KOY_A, KOY_G, alt=-.034, pay=.0110, omuz=-.012, kivrim=.0032, tur=50); yk, D, WC = yaka(G, U, KOY, KOY_G, d0=5, boy=.058, on_boy=-.004, alt=-.016, on_alt=0.0, ac=.002, us=1.0, kal=.0055, rmax=.060)
    y = np.linspace(G.belY + .02 * o, G.boyun - .012 * o, 50); P, N = on_nok(G, [U.Yg], 0 * y, y, .0014); boru(G, "biye", P, .0042 * o, BEYAZ, U.WC); [boru(G, "biye", L, .0034 * o, BEYAZ, WC) for L in (yk[0], yk[-1], yk[:, -1])]
    WW = sabit(G, Hips=.72, Spine=.28); y0 = G.belY - .006 * o; na, nr = 200, 30; aa = np.linspace(0, 2 * np.pi, na, endpoint=False)[:, None]; s = np.linspace(0, 1, nr)[None]; ph = lambda a, s: s * 3 + .16 * np.sin(a + .5) + .10 * np.sin(3 * a); C = ton3(PET, PET_A, PET_G)(np.cos(2 * np.pi * ph(aa, s)) * .6)
    halka_bel(G, [U.Yg, G.pant[3]], y0, .094, nr, lambda a, s: .003 + .0052 * np.abs(np.sin(np.pi * ph(a, s))) ** .5, C, "kusak", WW, pay=.0115, egim=.005); G.hedef["kusak"] = 4600; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak"]
    canta(G, Yb, -62, y0 - .040 * o, .040, .046, .017, H("47454c"), WW, dugme=LEV, kapak=.42, pay=.002)
    WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W); Yk = [kol_yuz(G)]
    for sd, ts in (("Left", (1.56, 1.635, 1.71)), ("Right", (1.62, 1.70))):
        for t in ts: P, Dn = kol_halka(G, sd, t, .0042, Yk, .0120, .0050, ALT, "halka", WT, bom=.0022, na=49, egim=.012)
    G.hedef["halka"] = 2400; pelerin(G, U)


if __name__ == "__main__": calistir("ss_kumogasumi", ss_kumogasumi)
