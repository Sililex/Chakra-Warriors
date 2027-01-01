"""set_chunin (oyunun yeleği) → sıfır gibi yenileme: tasarım, renk, parça aynı. python plan/blender/kiyafet/o3_chunin.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, ortak as O, yeni as YN
from kit import ss, nrm
from iyi import Is
from atolye import At, boya, UP, ON, SOL, METAL, g1, maximum_filter1d, cKDTree
g = sys.argv[1]; S = Is("set_chunin", g, 1); h = S.h; A = At(S); T, j, o = A.T, A.j, A.o; ob = 1.0 if g == "m" else .9; er = g == "m"
YES, KOY, LAC, IP = np.array([.45, .555, .44]), np.array([.36, .445, .345]), np.array([.12, .15, .30]), np.array([.27, .335, .255])
oy = lambda *L: np.concatenate([A.sim(h[i]["v0"], h[i]["W"]) for i in L])                       # parçaların oyundaki yeri, simetrik duruşta
# ================================================================ oyunun kumaşı: kol, paça, iç giysi, bel
for i, sd in ((7, "Right"), (8, "Left")):
    p = S.ince(i, 1, 2); A.omuz_indir(i, sd, .009, .024); q, _, _, L, Tt = S.kol_s(p["v"], sd); pr = O.birikim([(0, .0), (.10, .05), (L - .04, .16), (L + .03, .16), (Tt - .10, .12), (Tt - .03, .22), (Tt, .05)]); S.sim_kol(i, sd, pr, .03, Tt - .035)
for i in (3, 4):
    p = S.ince(i, 1, 2); y = p["v"][:, 1]; pr = O.birikim([(-1.05 * ob, 0), (-.85 * ob, .03), (-.62 * ob, .10), (-.52 * ob, .16), (-.44 * ob, .20), (-.40 * ob, .0), (0, 0)]); r = p["v"].copy(); r[:, 1] -= pr(-y); S.sim_ek(i, np.maximum(ss(.90 * ob, .94 * ob, y), ss(.445 * ob, .425 * ob, y)), r)
S.sim("eski" not in sys.argv)
for i, sd in ((7, "Right"), (8, "Left")): A.omuz_indir(i, sd, .009, .024)
hy = S.b("Hips")[1]; A.indir(2, lambda v: .008); A.indir(12, lambda v: .011)
for i in (3, 4): A.indir(i, lambda v: .012, lambda v: ss(hy - .10, hy - .02, v[:, 1]))
for i in (7, 8, 3, 4): p = h[i]; p["v"] = K.duzle(p["v"], p["f"], 2); S.ince(i, 1, 2)
for i in (2, 12): S.ince(i, 1, 3, .006)
# ================================================================ yelek gövdesi: tek parça dolgulu kabuk
E5, E1, E0 = oy(5), oy(1), oy(0); y0 = float(E5[:, 1].min()) + .004; bant = float(np.ptp(E5[:, 1])) * .96; ny = j["Neck"][1]; uc = j["UpperChest"][1]
on_ = lambda a: ss(-.5, .5, np.cos(a)); pay = lambda y, a: (.021 + (.004 + .010 * on_(a)) * ss(uc, y0 + .10, y) - .0085 * np.sin(a) ** 2 * ss(uc - .16, uc - .06, y)) * o          # kolun altına gelen yan ince: kol yeleğe girmez
def dolgu(p):
    """göğüs üstü dolgusu: yelek göğüsten yakaya düz çıkar, tüpler öne devrilmez"""
    m = (T.kolW < .3) & (np.abs(T.v[:, 0]) < .09) & (T.v[:, 1] > uc - .10) & (T.v[:, 1] < uc + .03); k = np.argmax(np.where(m, T.v[:, 2], -1)); yb, zb = T.v[k, 1], T.v[k, 2] + .021 * o; d = (p[:, 2] - zb + .30 * (p[:, 1] - yb) + 4.0 * p[:, 0] ** 2) * .95; return np.maximum.reduce([d, yb - .02 - p[:, 1], p[:, 1] - float(oy(30)[:, 1].max()) - .035, -p[:, 2], np.abs(p[:, 0]) - .10])
v0, f0 = A.kabuk(y0, pay, (.0195 * o, .0190 * o), sark=.045, ek=None if er else dolgu); Y0 = K.Yuzey(v0, f0); Wk = A.agir(v0, f0); al_ = oy(23, 24); ky = float(np.percentile(al_[:, 1], 3))
aj, ek = j["LeftUpperArm"], nrm((j["LeftLowerArm"] - j["LeftUpperArm"])[None])[0]; sol = al_[al_[:, 0] > 0]; alt = sol[np.argsort(sol[:, 1])[:10]].mean(0); rk = float(np.linalg.norm((alt - aj) - ek * ((alt - aj) @ ek))) + .004; print("KOLTUK y %.3f oyuk yarıçapı %.0f mm" % (ky, rk * 1000))
W0 = A.govde_agirligi(v0, f0, Wk, ky); zn = j["Neck"][2]; K9 = oy(9); yt = float(np.median(K9[:, 1])) - .004; zc = float((K9[:, 2].min() + K9[:, 2].max()) / 2); rx1, rz1 = float(np.ptp(K9[:, 0])) / 2 - .006, float(np.ptp(K9[:, 2])) / 2 - .006; rx0, rz0 = rx1 * 1.10, rz1 * 1.04; a0 = np.radians(37)
_ty = float(oy(30)[:, 1].max()) + .013; _q, _ = A.at(Y0, np.array([[0, _ty, .16]]), ON); bc = max(ny - .012 * o, _ty + .60 * (_q[0, 2] - zn)); print("GÖĞÜS çizgisi %.0f mm yükseldi" % ((bc - ny + .012 * o) * 1000))
def boyun(p):
    """önde düz göğüs çizgisi, yanda ve arkada yakanın içine kadar"""
    dz_ = (bc - p[:, 1]) - .60 * (p[:, 2] - zn); el = (np.hypot(p[:, 0] / rx0, (p[:, 2] - zc) / rz0) - .80) * .08; a = np.abs(np.arctan2(p[:, 0], p[:, 2] - zc)); return np.where(a > a0 + .06, np.maximum(dz_, el), np.minimum(dz_, _ty + .006 - p[:, 1]))
v, f, W = K.kes(v0, f0, np.minimum(boyun(v0), v0[:, 1] - y0 - .012), W0); v, f, W = K.kes(v, f, A.kol_oyugu(v, -.002 * o, rk), W); v, f, W = K.en_buyuk(v, f, W); v = K.kenar_duz(v, f, sig=.013); YK = dict(v=v, f=f, W=W); print("YELEK köşe", len(v))
# ---- etek: gövdeye oturan dolgulu kalın bant (tabak gibi açılmaz)
_, _, _, Pe, Ne = YN.halka(T, Y0, np.array([0, y0 + bant / 2, .010]), UP, bant, .010, na=84, yum=2.0); Ne = nrm(Ne * [1, 0, 1]); ve, fe, _ = YN.supur(Pe, Ne, np.tile(UP, (len(Pe), 1)), YN.yuvar(.0180, bant, .0085, 3) - [.0045, bant / 2], True); Yv0 = K.Yuzey(v0, f0); al0 = lambda q: (lambda r: Yv0.al(W0, r[1], r[2]))(Yv0.yakin(q)); ET = dict(v=ve, f=fe, W=al0(ve))
paca = [dict(v=A.sim(h[i]["v"], h[i]["W"]), W=h[i]["W"]) for i in (3, 4)]; KB = dict(v=v0, f=f0, W=W0); A.etek_bukum(dict(etek=ET, yelek=YK, kabuk=KB), "etek", paca, y0 + bant * .5, np.array([0, 0, .010])); W0 = KB["W"]
yv, yf, src, ast = K.kenarla(YK["v"], YK["f"], .0055, .030); A.ver("yelek", yv, yf, boya(yv, yf, YES, ast=ast, astar=KOY * .62, leke=.035), YK["W"][src], 2000)
A.ver("etek", ET["v"], ET["f"], boya(ET["v"], ET["f"], YES * .97, leke=.03, cukur=.5), ET["W"])
def sus(ad, v, f, c, W=None, hedef=None): A.ver(ad, v, f, c, al0(v) if W is None else W, hedef)
def dik(ad, v, f, P, c=IP, kapali=True, W=None, **k): x, y = A.dikis(v, f, P, kapali, **k); sus(ad, x, y, c, W)
for t_ in (-.22, .22): dik("etekdik", ET["v"], ET["f"], Pe + Ne * .0135 + UP * bant * t_, W=None)
yk_ = Pe + UP * (bant * .5 + .011); dik("belt_dik", YK["v"], YK["f"], yk_ + Ne * .002)
# kol oyuğu + boyun kenarı: ince biye ve dikiş
for Lb in K.donguler(YK["f"]):
    x = YK["v"][Lb]
    if len(Lb) < 24 or x[:, 1].mean() < ky - .05: continue
    P_ = PR.egri(g1(x, 3, axis=0, mode="wrap"), ad=.013, kapali=True); _, fi, w, _ = Yv0.yakin(P_); n = nrm(Yv0.al(Yv0.n, fi, w)); a, b = A.fitil(P_ + n * .0022, n, .0046, 6, True); sus("biye", a, b, KOY); t = nrm(np.roll(P_, -1, 0) - np.roll(P_, 1, 0)); ice = nrm(np.cross(t, n)); ice = ice * (np.sign((ice * (x.mean(0) - P_)).sum(1).mean()) * -1); dik("oyukdik", YK["v"], YK["f"], P_ + ice * .012 + n * .003)
# ================================================================ sırt parçası: yakanın altından inen düz kenarlı katman
sy0 = float(E1[:, 1].min()) + .002; sy1 = ny + .012 * o; sg = .118 * o if er else .112
harS = lambda x, y: A.at(Y0, np.c_[y * sg, (sy0 + sy1) / 2 + x * (sy1 - sy0) / 2, np.full(len(x), -.10)], -ON); vs, fs, cs = A.yastik(harS, .0060, .0035, 13, 25, b=.05); sus("sirtlik", vs, fs, boya(vs, fs, YES, cukur=.5)); dik("sirtdik", vs, fs, cs(.90)); Ys = K.Yuzey(vs, fs)
# ================================================================ omuz kapakları: göğüsten sırta tek parça, omzu arkadan da örter
OM = oy(11); ox0 = float(OM[:, 0].min()) + .003; ox1 = aj[0] + .026 * o; my = aj[1] - .055 * o; dg = {}
for sd, sg_ in (("l", 1), ("r", -1)):
    def harO(x, y):
        fi = np.radians(90 - x * (82 - 13 * ss(-.1, 1.0, y))); gx = (ox0 + ox1) / 2 + y * (ox1 - ox0) / 2; d = np.c_[np.zeros(len(x)), np.sin(fi), np.cos(fi)]; m = np.c_[gx * sg_, np.full(len(x), my), np.full(len(x), -.004)]; return A.at(Y0, m + d * .10, d, .16)
    vo, fo, co = A.yastik(harO, .0075, .0065, 31, 13, b=.16, gom=lambda x, y: .0025 + .0085 * ss(.45, .95, y)); Wo = al0(vo); Lo = K.komsu(fo, len(vo))
    for _ in range(30): Wo = .5 * Wo + .5 * (Lo @ Wo)
    sus("omuz_" + sd, vo, fo, boya(vo, fo, YES, cukur=.5, leke=.03), Wo); Yo = K.Yuzey(vo, fo); aO = lambda q: (lambda r: Yo.al(Wo, r[1], r[2]))(Yo.yakin(q))
    for k_ in (.88, .60): P_ = co(k_, 120); a, b = A.dikis(vo, fo, P_); sus("omuzdik_" + sd, a, b, IP, aO(a))
    P_, n = harO(np.array([.86]), np.array([.30])); q_, fi, w, _ = Yo.yakin(P_ + n * .012); nk = nrm(Yo.al(Yo.n, fi, w))[0]; X_ = nrm(np.cross(UP, nk)[None])[0]; a, b = YN.kutu(q_[0] + nk * .0010, X_, np.cross(nk, X_), nk, .0062, .0062, .0026, .0026); a, b = A.cit(q_[0], nk, .0066, .0042); sus("omuzcit_" + sd, a, b, METAL, aO(a)); dg[sd] = (vo, fo, Wo)
# ================================================================ yaka: dik, açık, dolgulu; üstünde kalın kıvrım, ön kenarında şerit
nu, nq = 56, 8; an = np.linspace(a0, 2 * np.pi - a0, nu); d = np.stack([np.sin(an), np.zeros(nu), np.cos(an)], 1)
YB = K.Yuzey(*PR.birlestir((v0, f0), (vs, fs), dg["l"][:2], dg["r"][:2])); tb, _ = A.at(YB, np.c_[d[:, 0] * rx0, np.full(nu, ny + .02), zc + d[:, 2] * rz0], UP, .10); by = g1(tb[:, 1], 2.5, mode="nearest") - .009; ark = ss(-.15, -.75, np.cos(an))[:, None]; hb, _ = A.at(YB, np.c_[d[:, 0] * rx0, np.full(nu, ny - .026 * o), zc + d[:, 2] * rz0], d, .12); hb = hb - d * .004; us = np.c_[d[:, 0] * rx1, np.full(nu, yt) - .012 * ss(.5, 1, np.cos(an)), zc + d[:, 2] * rz1]; al1 = np.c_[d[:, 0] * rx0, by, zc + d[:, 2] * rz0] * (1 - ark) + hb * ark; al1 = g1(al1, 1.5, axis=0, mode="nearest"); by = al1[:, 1]; kose_ = np.clip(1 - np.minimum(np.arange(nu), nu - 1 - np.arange(nu)) / 3, 0, 1); us[:, 1] -= .015 * (1 - np.sqrt(1 - kose_ ** 2)); q = np.linspace(0, 1, nq); G = al1[:, None] * (1 - q[None, :, None]) + us[:, None] * q[None, :, None]; G = G - (d[:, None] * (.006 * np.sin(np.pi * q))[None, :, None])
nn = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); kal = .0085 * (1 if (nn * d[:, None]).sum() > 0 else -1); vy, fy = YN.levha(G, kal)
if (K.normaller(vy, fy)[:nu * nq] * np.repeat(d, nq, 0)).sum() < 0: fy = fy[:, ::-1]
ib, iN = s_ = A.ad.index("UpperChest"), A.ad.index("Neck"); WB = al0(al1); WB[:, [k for k, x in enumerate(A.ad) if "Arm" in x]] *= .25; WB /= WB.sum(1, keepdims=True); WB = g1(WB, 6, axis=0, mode="nearest")
def yW(p):
    """yakanın dibi yelekle, ağzı boyunla döner"""
    a = np.arctan2(p[:, 0], p[:, 2] - zc) % (2 * np.pi); k = np.interp(a, an, np.arange(nu)); i0 = np.clip(k.astype(int), 0, nu - 2); t = (k - i0)[:, None]; W = WB[i0] * (1 - t) + WB[i0 + 1] * t; b = np.interp(a, an, by); m = (.62 * ss(.15, 1.0, (p[:, 1] - b) / (yt - b)))[:, None]; W = W * (1 - m); W[:, iN] += m[:, 0]; return W
ic = np.zeros(len(vy)); ic[nu * nq:2 * nu * nq] = 1; cy = boya(vy, fy, YES, cukur=.45, leke=.03); cy = np.where(ic[:, None] > 0, KOY * .80, cy); sus("yaka", vy, fy, cy, yW(vy))
orta = G - d[:, None] * .0042; Pr = np.concatenate([orta[0, 1:-1], orta[:, -1] + UP * .002, orta[-1, -2:0:-1]]); Nr = np.concatenate([np.tile(d[0], (nq - 2, 1)), d, np.tile(d[-1], (nq - 2, 1))]); m_ = 80; Pr, Nr = YN.yumusat(YN.yeniden(Pr, m_), 1.6), nrm(YN.yumusat(YN.yeniden(Nr, m_), 2.0)); a, b = A.fitil(Pr, Nr, .0092 if er else .0084, 8); sus("yakakat", a, b, boya(a, b, YES * 1.05, cukur=.3, leke=.02), yW(a))
Yy = K.Yuzey(vy, fy)
for k_, c0_ in ((.80, 0), (.72, 0)): P_ = al1 * (1 - k_) + us * k_ + d * .004; dik("yakadik", vy, fy, P_[3:-3], kapali=False, W=None if 0 else yW(A.dikis(vy, fy, P_[3:-3], False)[0]))
for uc_, sg_ in ((0, 1), (nu - 1, -1)):                                                          # ön kenar şeridi (klapa)
    L_ = np.stack([G[uc_ + sg_ * k_, 1:-1] + d[uc_ + sg_ * k_] * .0012 for k_ in range(0, 5)]); n_ = np.cross(np.gradient(L_, axis=0), np.gradient(L_, axis=1)); vk, fk = YN.levha(L_, .0040 * (1 if (n_ * d[uc_]).sum() > 0 else -1)); fk = fk if (K.normaller(vk, fk)[:L_.shape[0] * L_.shape[1]] * d[uc_]).sum() > 0 else fk[:, ::-1]; vk = vk + d[uc_] * .0036; sus("klapa", vk, fk, boya(vk, fk, YES * .93, cukur=.3, leke=.03), yW(vk)); P_ = G[uc_ + sg_ * 3, 1:-1] * .5 + G[uc_ + sg_ * 4, 1:-1] * .5 + d[uc_] * .006; x, y = A.dikis(vk, fk, P_, False); sus("klapadik", x, y, IP, yW(x))
# ================================================================ boğazlı iç giysi: boyunda temiz yaka
bz = float(oy(6)[:, 1].max()) - .012; v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0062 * o, [-.17, uc + .02, -.18], [.17, bz + .05, .17], h=.0090, yum=1.1, duz=5); v, f = K.kes(v, f, bz - v[:, 1] - .42 * (v[:, 2] - zn)); v, f = K.kes(v, f, v[:, 1] - uc - .035); v, f = K.kes(v, f, .115 * o - np.abs(v[:, 0])); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f); Wi = K.agirlik(v, f, T.Y, T.W, 12); A.ver("bogaz", v, f, boya(v, f, LAC, cukur=.5), Wi, 700)
Lu = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if Lu: P_ = YN.yumusat(YN.yeniden(v[max(Lu, key=len)], 36, True), 1.4, True); N_ = nrm((P_ - P_.mean(0)) * [1, .1, 1]); a, b, _ = YN.supur(P_, N_, np.tile(-UP, (36, 1)), YN.yuvar(.0062, .026 * o, .0026, 2) - [.0022, .003], True); Yi = K.Yuzey(v, f); _, fi, w, _ = Yi.yakin(a); A.ver("bogazkat", a, b, LAC * 1.12, Yi.al(Wi, fi, w))
# ================================================================ göğüs: cep altlığı, üçer parşömen tüpü, kapak, kuşak, düğme, taban
TU = [oy(i) for i in (30, 31, 32)]; ty0, ty1 = float(TU[0][:, 1].min()) + .004, float(TU[0][:, 1].max()) - .001; cx = [float(t[:, 0].mean()) for t in TU]; ay = cx[1] - cx[0]; KU = oy(71); kyy = float(KU[:, 1].mean()); TA = oy(72); tay = float(TA[:, 1].mean())
if not er: ay = .0245; cx = [cx[0] + ay * k for k in range(3)]
yr = ay * .5 - .0009; pb0, pb1 = cx[0] - ay * .5 - .008, cx[2] + ay * .5 + .008
for sd, sg_ in (("l", 1), ("r", -1)):
    fx = lambda x, y: A.at(Y0, np.c_[x, y, np.full(len(x), .16)], ON)
    har = lambda x, y: fx(sg_ * ((pb0 + pb1) / 2 + y * (pb1 - pb0) / 2), (ty0 + ty1) / 2 + x * ((ty1 - ty0) / 2 + .009)); vp, fp, cp = A.yastik(har, .0022, .0008, 15, 13, b=.06); mP, nP = har(np.zeros(1), np.zeros(1)); Wm = al0(har(np.linspace(-.7, .7, 9), np.linspace(-.6, .6, 9))[0]).mean(0); sert = lambda q: .25 * al0(q) + .75 * Wm           # cep takımı tek parça bükülür: koşarken ezilmez
    sus("cepalt_" + sd, vp, fp, boya(vp, fp, KOY * .94, cukur=.4), sert(vp)); x, y = A.dikis(vp, fp, cp(.95)); sus("cepdik_" + sd, x, y, IP, sert(x)); KV = [(vp, fp)]
    for c_ in cx:
        m2 = 13; yy = (ty0 + ty1) / 2 + (ty1 - ty0) / 2 * np.sin(np.linspace(-np.pi / 2, np.pi / 2, m2)); q_, n_ = fx(np.full(m2, sg_ * c_), yy); u = (yy - yy.mean()) / np.ptp(yy); zf = np.polyval(np.polyfit(u, q_[:, 2], 1), u); xf = np.full(m2, sg_ * c_); zf += max(0, float((q_[:, 2] - zf).max()) - .002); P_ = np.c_[xf, yy, zf]; Tn = nrm((P_[-1] - P_[0])[None])[0]; N1 = nrm((n_.mean(0) - Tn * (n_.mean(0) @ Tn))[None])[0]; X1 = np.cross(Tn, N1); th = np.linspace(0, 2 * np.pi, 11, endpoint=False); t_ = np.sin(np.linspace(-np.pi / 2, np.pi / 2, m2)); ol = np.sqrt(np.clip(1 - np.abs(t_) ** 7, .03, 1))
        pr = np.stack([np.stack([np.sin(th) * .0125 * o * k_ + .003, np.cos(th) * yr * k_], 1) for k_ in ol]); vt, ft, _ = YN.supur(P_, np.tile(N1, (m2, 1)), np.tile(X1, (m2, 1)), pr); sus("tup_" + sd, vt, ft, boya(vt, ft, YES * 1.02, cukur=.4, leke=.05, olcek=.05), sert(vt)); KV.append((vt, ft))
        m = yy > kyy - .004; t2 = kyy - .004 + (ty1 + .0062 - kyy) * np.sin(np.linspace(0, np.pi / 2, 7)); Pk = np.stack([np.interp(t2, yy, P_[:, k]) for k in range(3)], 1); Pk[:, 1] = t2; w2 = np.sin(np.linspace(0, np.pi / 2, 7)); o2 = np.sqrt(np.clip(1 - w2 ** 6, .05, 1)); pr = np.stack([np.stack([np.sin(th) * (.0125 * o + .0022) * k_ + .003, np.cos(th) * (yr + .0006) * k_], 1) for k_ in o2]); vt, ft, _ = YN.supur(Pk, np.tile(N1, (7, 1)), np.tile(X1, (7, 1)), pr); sus("tupkapak_" + sd, vt, ft, boya(vt, ft, YES * .88, cukur=.3, leke=.04), sert(vt)); KV.append((vt, ft))
    YT = K.Yuzey(*PR.birlestir((v0, f0), *KV))
    def bantla(ad, y, x0, x1, en, kal, renk, bas=9):
        """tüplerin üstünden gergin geçen şerit"""
        xx = np.linspace(x0, x1, 44); q_, _ = A.at(YT, np.c_[sg_ * xx, np.full(44, y), np.full(44, .16)], ON); z = maximum_filter1d(q_[:, 2], bas, mode="nearest"); z = np.maximum(g1(z, 2.2, mode="nearest"), g1(q_[:, 2], .8, mode="nearest")); z[[0, -1]] = q_[[0, -1], 2] - .001; P_ = np.c_[sg_ * xx, np.full(44, y), z]; T_ = nrm(np.gradient(P_, axis=0)); N_ = nrm(np.cross(T_, UP)); N_ = N_ * np.sign(N_[:, 2:].mean()); a, b, _ = YN.supur(P_, N_, np.tile(UP, (44, 1)), YN.yuvar(kal, en, kal * .4, 2) - [.0012, en / 2]); sus(ad + sd, a, b, boya(a, b, renk, cukur=.3, leke=.02), sert(a)); return P_, N_, a, b
    P_, N_, a, b = bantla("kusak_", kyy, pb0 - .004, pb1 + .002, .0235 * o, .0052, YES * .96)
    for e_ in (-.36, .36): x, y = A.dikis(a, b, P_[2:-2] + N_[2:-2] * .005 + UP * .0235 * o * e_, False); sus("kusakdik_" + sd, x, y, IP, sert(x))
    for c_ in cx: k = int(np.argmin(np.abs(np.abs(P_[:, 0]) - c_))); X_ = nrm(np.cross(UP, N_[k])[None])[0]; a, b = A.cit(P_[k] + N_[k] * .0038, N_[k], .0056 * o, .0040); sus("dugme_" + sd, a, b, np.array([.25, .31, .235]), sert(a))
    bantla("ledge_", tay, pb0 - .003, pb1 + .001, .0165 * o, .0052, YES * .90)
# ================================================================ fermuar: düz tek çizgi
FE = oy(33); fy1 = float(FE[:, 1].max()); yy = np.linspace(y0 + bant - .004, min(fy1, _ty - .012) if er else _ty - .012, 34); q_, n_ = A.at(Y0, np.c_[np.zeros(34), yy, np.full(34, .16)], ON); q_[:, 0] = 0; q0_ = q_.copy(); q_ = YN.yumusat(q_, 1.2); q_[:, 2] = np.maximum(q_[:, 2], q0_[:, 2]) + .0016; T_ = nrm(np.gradient(q_, axis=0)); N_ = nrm(np.cross(np.tile(SOL, (34, 1)), T_)); N_ = N_ * np.sign(N_[:, 2:].mean()); X_ = np.tile(SOL, (34, 1))
for ad, en, kal, c in (("ferm_a", .0170, .0030, KOY * .85), ("ferm_b", .0066, .0052, np.array([.84, .85, .83]))): a, b, _ = YN.supur(q_, N_, X_, YN.yuvar(kal, en, kal * .35, 2) - [.0010, en / 2]); sus(ad, a, b, c)
for x_ in (-.0155, .0155): x, y = A.dikis(YK["v"], YK["f"], q_[1:-1] + SOL * x_ + N_[1:-1] * .003, False); sus("fermdik", x, y, IP)
a, b = YN.kutu(q_[-3] + N_[-3] * .0072, SOL, T_[-3], N_[-3], .0060, .0085, .0026, .0016); sus("ferm_u", a, b, METAL); a, b = YN.kutu(q_[-4] + N_[-4] * .0084 - T_[-4] * .010, SOL, T_[-4], N_[-4], .0036, .0120, .0014, .0010); sus("ferm_u2", a, b, METAL * .88)
# ================================================================ girdaplar: sırt + iki kol, tam yuvarlak
kay = S if er else Is("set_chunin", "m", 1); SI = oy(13, 20); yc = float((SI[:, 1].min() + SI[:, 1].max()) / 2); M_, _ = A.at(Y0, np.array([[0, yc, -.12]]), -ON)
KG = [dict(kay.h[i], v0=(lambda p: K.lbs(K.lbs(p["v0"], p["W"], kay.M, None, True), p["W"], T.MA if er else kay.P.M("durus")))(kay.h[i])) for i in (13, 20)]
for k_, (a, b, c) in enumerate(A.amblem(KG, Y0, M_[0], -ON, .078 * o if er else .072)): sus("arma_s%d" % k_, a, b, c[:, :3])
Yk = K.Yuzey(*PR.birlestir((h[7]["v"], h[7]["f"]), (h[8]["v"], h[8]["f"]))); kW = np.concatenate([h[7]["W"], h[8]["W"]])
for L_ in ((21, 25), (22, 26)):
    x = np.concatenate([h[i]["v0"] for i in L_]); mer = (x.min(0) + x.max(0)) / 2; n1 = np.linalg.svd(x - x.mean(0), full_matrices=False)[2][2]; n1 = n1 * np.sign(n1[0] * mer[0]); q_, fi, w, _ = Yk.yakin(mer[None]); R = .0375 * o
    for i, (a, b, c) in zip(L_, A.amblem(KG, Yk, q_[0], n1, R)): _, fi, w, _ = Yk.yakin(a); S.sira.append(lambda i=i, a=a, b=b, c=c, W=Yk.al(kW, fi, w): S.ver("arma%d" % i, a, b, np.c_[c[:, :3], np.zeros(len(a))], W / W.sum(1, keepdims=True)))
# ================================================================ yeleğin altında kalan kumaş: gömülür, yelekle bükülür, görünmeyen kesilir
YD = K.Yuzey(A.dur(YK["v"], YK["W"]), YK["f"]); kt = cKDTree(np.concatenate([PR.egri(YD.v[l], ad=.005, kapali=True) for l in K.donguler(YK["f"]) if YK["v"][l][:, 1].mean() > ky - .05])); WY = YK["W"]
for i in (7, 8, 23, 24): S.ince(i, 1 if i > 20 else 0, 2)
kq = lambda i, v: S.kol_s(v, "Right" if i == 7 else "Left")[0]
for i in (2, 23, 24, 7, 8): S.icine(i, YD, .0040, (lambda v, i=i: kq(i, v) < .10) if i in (7, 8) else None)
for i in (7, 8, 23, 24, 2):
    p = h[i]; q_, fi, w, uz = YD.yakin(p["v"]); uz = uz + (.2 * ss(.055, .11, kq(i, p["v"])) if i in (7, 8) else 0); ici = ((p["v"] - q_) * nrm(YD.al(YD.n, fi, w))).sum(1) < .002; kd = kt.query(q_)[0]; isr = ((p["v"] - q_) * nrm(YD.al(YD.n, fi, w))).sum(1); gb = (.92 * ss(.016, -.004, isr) * ss(.105, .050, kq(i, p["v"])) if i in (7, 8) else .75 * ss(.055, .012, uz))[:, None]; W = p["W"] * (1 - gb) + YD.al(WY, fi, w) * gb; La = K.komsu(p["f"], len(W)); yer = ss(.12, .06, uz)[:, None]
    for _ in range(24): W = W * (1 - .5 * yer) + .5 * yer * (La @ W)
    p["W"] = W / W.sum(1, keepdims=True); n0 = len(p["v"])
    if i in (7, 8, 2): p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], np.where(ici & (uz < .06), .030 - kd, .05), p["c"], p["W"]) if i != 2 else K.kes(p["v"], p["f"], np.where(ici & (uz < .08) & (p["v"][:, 1] > hy + .06), .040 - kd, .05), p["c"], p["W"])
    if i == 2: p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], S.b("Neck")[1] - .035 - p["v"][:, 1], p["c"], p["W"])
    if i in (7, 8): p["v"], p["f"], p["c"], p["W"] = K.en_buyuk(p["v"], p["f"], p["c"], p["W"], en_az=.3)
    else: p["v"], p["f"], p["c"], p["W"] = K.ayikla(p["v"], p["f"], p["c"], p["W"])
    print("ALT KAT", i, n0, "->", len(p["v"]))
# ================================================================ manşet, uyluk, kese, baldır sargısı: oyunun parçaları
for i in (18, 19): S.ince(i, 1, 2, .006)
Hp = S.host(3, 4)
for i in (14, 15, 16, 17): S.sar(i, Hp, .0020)
for i in (39, 40, 66): S.tasi(i, Hp); S.ince(i, 1, 2)
for i in list(range(44, 64)) + [41, 42]: S.ince(i, 1, 2)
A.yasla((41, 42), K.Yuzey(*PR.birlestir(*[(h[i]["v"], h[i]["f"]) for i in (12, 3, 4)])))
kb = dict(e0=.0012, yum=8, leke=.035, olcek=.18)
for i, a in ((7, "kol_r"), (8, "kol_l")): S.duz(a, i, 1400, cukur=1.0, **kb)
for i, a in ((3, "paca_r"), (4, "paca_l")): S.duz(a, i, 1500, cukur=1.2, **kb)
S.duz("ic", 2, 600, **kb); S.duz("bel", 12, 420, **kb)
for i in (23, 24): S.duz("alt%d" % i, i, 200)
for i in (18, 19): S.kumas("manset%d" % i, i, .004, .012, 300, **kb)
for i in range(14, 18): S.duz("uyluk%d" % i, i, 230, leke=.05, olcek=.04, cukur=1.1, e0=.0009)
for i in range(44, 64): S.duz("sargi%d" % i, i, 96, leke=.05, olcek=.04, cukur=1.1, e0=.0009)
for i in (41, 42): h[i]["c"] = h[i]["c"] * 0 + np.array([.335, .335, .345]) * (h[i]["c"].mean(1, keepdims=True) / h[i]["c"].mean())
for i in (39, 40, 41, 42): S.duz("kese%d" % i, i, 170, leke=.03, olcek=.05, koru=1)
S.duz("dugme66", 66, 60, cukur=.4, leke=0)
S.ayak(); S.bitir()
