"""Küçük, işe yarar detaylar: her köyün / kıyafetin kendi eşyası (kemere asılı su kabağı, parşömen, çan, havlu, kunai kılıfı, senbon...).
Asılı olanlar "sark<no>" adıyla tek parça sallanır, bez uçları "uc" adıyla kumaş gibi (salla.py). ekle(G, ad) tarifin sonunda çağrılır."""
from ozgun2 import *
AHSAP = R(.50, .335, .20); IP = R(.70, .60, .44); DERI = R(.285, .19, .125); KAGIT = R(.88, .83, .70); MET = R(.62, .63, .67); ALTIN = R(.82, .60, .20)


class Esya:
    def __init__(s, G): s.G = G; s.no = 0; s.o = G.o
    def yer(s, aci, dy=0.0, dis=.0):
        """kuşağın / kemerin dış yüzünde nokta"""
        G = s.G; a = np.radians(aci); y = G.belY + dy * s.o; Z_ = R(np.sin(a), 0, np.cos(a)); X_ = np.cross(UP, Z_); q = None
        if getattr(G, "bP", None) is not None: i = int(np.argmin(np.linalg.norm(nrm(G.bP * [1, 0, 1]) - Z_, axis=1))); q = G.bP[i].copy(); Z_ = nrm((G.bN[i] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_)
        G.yz(); p = G.cevre(a, G.belY - .045 * s.o)[0]; p = p if np.isfinite(p).all() else Z_ * .14
        if q is None: q = p.copy()
        r = max(q @ Z_, p @ Z_); q = q + Z_ * (r - q @ Z_ + dis); q[1] = (q[1] if getattr(G, "bP", None) is not None else y) + dy * s.o; return q, X_, Z_
    def ver(s, ad, v, f, renk, q):
        W = Y.agirlik_kop(s.G.T, q[None], s.G.T.v[s.G.T.kolW < .3], s.G.T.W[s.G.T.kolW < .3]); s.G.T.ekle(ad, v, f, renk, np.repeat(W, len(v), 0))
    def torna(s, ad, q, ek, prof, renk, kok, n=16):
        """profil [(yükseklik, yarıçap)] eksen çevresinde; uçlar kapalı"""
        ek = nrm(np.asarray(ek, float)[None])[0]; A = nrm(np.cross(ek, R(.13, .21, .97))[None])[0]; B = np.cross(ek, A); a = np.arange(n) * 2 * np.pi / n; D = np.outer(np.cos(a), A) + np.outer(np.sin(a), B); H = [(h, max(r, .0002)) for h, r in prof]; H = [(H[0][0], .0002)] + H + [(H[-1][0], .0002)]
        V = np.concatenate([q + ek * h + D * r for h, r in H]); i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]] + n * k for k in range(len(H) - 1)]); m = V[F]; c = q + ek * ((m.mean(1) - q) @ ek)[:, None]; F = F if np.einsum("ij,ij->i", np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]), m.mean(1) - c).sum() > 0 else F[:, ::-1]; s.ver(ad, V, F, renk, kok)
    def ip(s, ad, P, r, renk, kok): P = np.asarray(P, float); P = Y.yumusat(Y.yeniden(P, 12), 1); T = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T, R(.31, .1, .94))); B = np.cross(T, N); v, f, _ = Y.supur(P, N, B, [(np.cos(a) * r, -np.sin(a) * r) for a in np.arange(6) * np.pi / 3], False); s.ver(ad, v, f, renk, kok)
    def yeni(s): s.no += 1; return "sark%d" % s.no

    def kabak(s, aci, renk=AHSAP, boy=.115, ip=R(.55, .13, .12)):
        """hyōtan: iki boğumlu su kabağı, boğazında kırmızı ip, ağaç tıpa"""
        ad = s.yeni(); b = boy * s.o; q, X_, Z_ = s.yer(aci, -.004, .030 * boy / .115); u = q - UP * .022 * s.o; P = [(0, .0052), (.05, .0068), (.10, .0072), (.17, .0125), (.26, .0185), (.36, .0205), (.45, .0170), (.52, .0128), (.58, .0165), (.66, .0245), (.76, .0290), (.86, .0275), (.94, .0190), (1.0, .0070)]; k = boy / .115 * s.o
        s.torna(ad, u, -UP, [(h * b, r * k) for h, r in P], renk, q); s.torna(ad, u + UP * .012 * s.o, -UP, [(0, .0042 * k), (.014 * s.o, .0046 * k)], renk * .55, q); s.torna(ad, u - UP * .52 * b, -UP, [(-.004 * s.o, .0150 * k), (.004 * s.o, .0150 * k)], ip, q); s.ip(ad, [q - Z_ * .022 + UP * .012 * s.o, q - Z_ * .004 + UP * .008 * s.o, u - UP * .25 * b + Z_ * .021 * k, u - UP * .50 * b + Z_ * .0145 * k], .0021, ip, q)
    def can(s, aci, r=.0165, renk=ALTIN, ip=R(.42, .22, .48)):
        """suzu: yarıklı küçük çan, ipiyle"""
        ad = s.yeni(); q, X_, Z_ = s.yer(aci, .0, .020); r = r * s.o; c = q - UP * (.052 * s.o); a = np.linspace(0, np.pi, 11); s.torna(ad, c, UP, [(-np.cos(x) * r, np.sin(x) * r) for x in a], renk, q, 18); s.torna(ad, c - UP * .12 * r, UP, [(-.10 * r, 1.03 * r), (.10 * r, 1.03 * r)], renk * .35, q, 18); s.torna(ad, c + UP * r * 1.02, UP, [(-.001, .0042), (.006, .0042)], renk * .8, q, 8); s.ip(ad, [q - Z_ * .014 + UP * .008, q - UP * .012, c + UP * r], .0022, ip, q)
    def parsomen(s, aci=180, renk=R(.62, .13, .11), boy=.150, r=.0165, dy=-.026, kagit=KAGIT):
        """makimono: bele yatay takılı parşömen; ağaç göbek uçları, iki bağ"""
        q, X_, Z_ = s.yer(aci, dy, r * s.o + .006); b = boy * s.o / 2; r *= s.o; ad = "esya"
        s.torna(ad, q, X_, [(-b, r * .90), (-b + .002, r), (b - .002, r), (b, r * .90)], renk, q, 20)
        for sg in (-1, 1): s.torna(ad, q + X_ * sg * b, X_ * sg, [(0, r * .80), (.004, r * .80)], kagit, q, 16); s.torna(ad, q + X_ * sg * (b + .003), X_ * sg, [(0, r * .42), (.010, r * .42), (.0115, r * .56), (.016, r * .56), (.018, r * .40)], AHSAP * .8, q, 12); s.torna(ad, q + X_ * sg * b * .48, X_, [(-.0045, r * 1.07), (.0045, r * 1.07)], kagit * .92, q, 20); s.ip(ad, [q + X_ * sg * b * .48 + UP * r * .9 - Z_ * .004, q + X_ * sg * b * .48 + UP * (r + .016) - Z_ * (r + .001), q + X_ * sg * b * .48 + UP * (r + .030) - Z_ * (r + .010)], .0028, DERI, q)
    def havlu(s, aci, renk, boy=.150, en=.030, serit=None):
        """tenugui: kemere sıkıştırılmış bez; ucu sallanır"""
        q, X_, Z_ = s.yer(aci, .0, .007); o = s.o; u = np.linspace(0, 1, 14)
        for k, (dx, L, e, sh) in enumerate(((0, boy, en, 1.0), (.012, boy * .74, en * .86, .86))):
            M = q + X_ * dx * o + UP * .010 * o - np.outer(u, UP) * L * o + Z_ * (.010 - .004 * k + .008 * np.sin(u * np.pi * .7))[:, None]; w = e * o * (.62 + .38 * ss(0, .5, u)); x = np.linspace(-1, 1, 7); Gd = np.stack([M + X_ * (w * t)[:, None] + Z_ * (.0035 * np.cos(t * 5.2) * ss(0, .3, u))[:, None] for t in x], 1); vv, ff = Y.levha(Gd, .0030); c = np.tile(np.asarray(renk, float) * sh, (len(vv), 1)); h = (q[1] + .010 * o - vv[:, 1]) / (L * o)
            if serit is not None: c[(h > .80) & (h < .93)] = serit
            s.ver("uc", vv, ff, c, q)
        s.G.T.ekle("esya", *Y.kutu(q + Z_ * .004 + UP * .004, X_, UP, Z_, en * o * .60, .0125 * o, .0085, .005), np.asarray(renk, float) * .92, np.repeat(Y.agirlik_kop(s.G.T, q[None], s.G.T.v[s.G.T.kolW < .3], s.G.T.W[s.G.T.kolW < .3]), len(Y.kutu(q, X_, UP, Z_, .01, .01, .01, .004)[0]), 0))
    def ot(s, aci, renk=R(.36, .50, .17), n=9):
        """bir tutam şifalı ot: iple bağlı saplar, dilimli yapraklar"""
        ad = s.yeni(); q, X_, Z_ = s.yer(aci, .0, .018); rg = np.random.default_rng(3); o = s.o; c = q - UP * .018 * o
        for i in range(n):
            t = rg.uniform(-.55, .55); e = nrm((-UP + X_ * t + Z_ * rg.uniform(-.05, .30))[None])[0]; L = rg.uniform(.070, .105) * o; T = c + e * L; yn = nrm(np.cross(e, Z_)[None])[0]; u = np.linspace(0, 1, 8); w = .0105 * o * np.sin(np.pi * u ** .75) + .0010; M = c + np.outer(u, e) * L + Z_ * (.006 * np.sin(u * np.pi))[:, None]; Gd = np.stack([M + np.outer(w * x, yn) - Z_ * .003 * (1 - abs(x)) * -1 for x in (-1, 0, 1)], 1); vv, ff = Y.levha(Gd, .0014); s.ver(ad, vv, ff, np.asarray(renk) * rg.uniform(.78, 1.18), q)
        s.torna(ad, c + UP * .004, UP, [(-.007, .0080), (.007, .0080)], IP, q, 10); s.ip(ad, [q - Z_ * .012 + UP * .010, q, c + UP * .004], .0022, IP, q)
    def kese2(s, aci, renk=DERI, boy=1.0, ip=IP):
        """büzgülü ağızlı bez kese: ipten sallanır"""
        ad = s.yeni(); q, X_, Z_ = s.yer(aci, .0, .024 * boy); k = boy * s.o; u = q - UP * .014 * k; P = [(0, .0150), (.006, .0125), (.013, .0085), (.020, .0135), (.032, .0215), (.048, .0255), (.062, .0235), (.072, .0150), (.076, .0050)]; s.torna(ad, u, -UP, [(h * k, r * k) for h, r in P], renk, q, 14); s.torna(ad, u - UP * .013 * k, UP, [(-.0028, .0102 * k), (.0028, .0102 * k)], ip, q, 12); s.ip(ad, [q - Z_ * .020 + UP * .010, q - Z_ * .004, u - UP * .012 * k + Z_ * .009 * k], .0021, ip, q)
    def senbon(s, sd="Left", n=4):
        """kolluğun dışında deri kayışa dizili ince iğneler"""
        G = s.G; a, b = G.j[sd + "LowerArm"], G.j[sd + "Hand"]; ek = nrm((b - a)[None])[0]; dis = nrm((UP - ek * ek[1])[None])[0]; yn = np.cross(ek, dis); G.yz(); O = a + (b - a) * .55; t = G.D.isin((O + dis * .2)[None], -dis[None], .3)[0][0]; r = .2 - t if np.isfinite(t) else .04; T = G.T
        def ekle(v, f, c): T.ekle("esya", v, f, c, Y.agirlik_kop(T, v, T.v, T.W))
        for i in range(n): q = O + dis * (r + .0052) + yn * (i - (n - 1) / 2) * .0082; v, f, _ = Y.supur(q + np.outer(np.linspace(-.052, .052, 8) * s.o, ek), np.tile(dis, (8, 1)), np.tile(yn, (8, 1)), [(np.cos(x) * .0017, -np.sin(x) * .0017) for x in np.arange(6) * np.pi / 3], False); ekle(v, f, MET)
        for u in (-.026, .026): ekle(*Y.kutu(O + ek * u * s.o + dis * (r + .0050), yn, ek, dis, .0190, .0062, .0052, .0022), DERI)
    def yelpaze(s, aci=168, renk=R(.88, .85, .76), arma=R(.76, .16, .13)):
        """uchiwa: arkadan obiye sokulu yuvarlak yelpaze"""
        q, X_, Z_ = s.yer(aci, .0, .012); o = s.o; ek = nrm((UP + X_ * .38 + Z_ * .10)[None])[0]; yn = nrm(np.cross(ek, Z_)[None])[0]; nn = np.cross(yn, ek); nn = nn if nn @ Z_ > 0 else -nn; c = q + ek * .118 * o + Z_ * .012; a = np.arange(28) * 2 * np.pi / 28
        def disk(r, h0, h1, renk_, mer, sy=.92): V = np.concatenate([mer + (np.outer(np.cos(a), yn) + np.outer(np.sin(a) * sy, ek)) * r * k + nn * h for k, h in ((.001, h0), (1, h0), (1, h1), (.001, h1))]); i = np.arange(28); j = (i + 1) % 28; F = np.concatenate([np.r_[np.c_[i, j, j + 28], np.c_[i, j + 28, i + 28]] + 28 * k for k in range(3)]); m = V[F]; F = F if np.einsum("ij,ij->i", np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]), m.mean(1) - V.mean(0)).sum() > 0 else F[:, ::-1]; s.ver("esya", V, F, renk_, q)
        disk(.072 * o, -.0016, .0016, renk, c); disk(.034 * o, .0012, .0026, arma, c, 1.0); s.torna("esya", q - ek * .030 * o + Z_ * .012, ek, [(0, .0042), (.095 * o, .0036)], AHSAP, q, 8)
    def yama_diz(s, renk): pass


KILIF = {"set_anbu_ame": 1, "set_anbu_iwa_2": 1, "set_anbu_kiri": 1, "set_anbu_kiri_2": 1, "set_anbu_kiri_3": 1, "set_anbu_oto_2": 1, "set_anbu_kumo_2": 1, "set_anbu_suna": 1, "set_anbu_suna_2": 1, "set_anbu_tani_3": 1, "set_anbu_ame_2": 1, "set_shimo_jonin": 1, "set_yu_jonin": 1, "set_tani_jonin": 1}


def ekle(G, ad):
    E = Esya(G); k = ad.replace("set_", "")
    try:
        if ad in KILIF and getattr(G, "pant", None) is not None and "bant" not in {p["ad"] for p in G.T.parca}: G.kilif()
    except Exception as e: print("kılıf olmadı", ad, repr(e)[:120])
    D = {
        "anbu_ame": lambda: (E.kese2(66, R(.33, .29, .37)), E.senbon("Left")), "anbu_ame_2": lambda: (E.senbon("Right"), E.kese2(118, R(.30, .27, .33))), "anbu_ame_3": lambda: (E.senbon("Left", 5), E.kese2(-112, R(.30, .27, .33), .9)),
        "anbu_iwa": lambda: E.kabak(142, R(.56, .35, .19)), "anbu_iwa_2": lambda: E.parsomen(180, R(.47, .30, .17)), "anbu_iwa_3": lambda: E.kese2(66, R(.50, .37, .23), 1.1),
        "anbu_kumo": lambda: E.parsomen(180, R(.86, .62, .16)), "anbu_kumo_2": lambda: E.kese2(-118, R(.20, .20, .23)), "anbu_kumo_3": lambda: E.kese2(74, R(.20, .20, .23)),
        "anbu_kusa": lambda: E.ot(62), "anbu_kusa_2": lambda: (E.ot(-64), E.kabak(128, R(.60, .47, .22))), "anbu_kusa_3": lambda: (E.ot(58), E.kese2(-66, R(.42, .33, .18))),
        "anbu_oto": lambda: (E.can(58), E.can(70, .0130)), "anbu_oto_2": lambda: (E.can(-60), E.senbon("Left")), "anbu_oto_3": lambda: (E.can(54), E.can(64, .0135), E.can(74, .0115)),
        "anbu_shimo": lambda: E.kese2(64, R(.80, .76, .70), 1.15, R(.30, .33, .38)), "anbu_shimo_2": lambda: E.parsomen(180, R(.62, .68, .74)), "anbu_shimo_3": lambda: E.kese2(-66, R(.80, .76, .70), 1.1, R(.30, .33, .38)),
        "anbu_taki": lambda: E.kabak(118, R(.33, .47, .40), ip=R(.86, .87, .72)), "anbu_taki_2": lambda: E.parsomen(180, R(.17, .45, .38)), "anbu_taki_3": lambda: E.kabak(66, R(.33, .47, .40), .100, R(.86, .87, .72)),
        "anbu_tani": lambda: E.parsomen(180, R(.78, .42, .16), .170, .0195), "anbu_tani_2": lambda: E.kese2(116, R(.55, .33, .17), 1.1), "anbu_tani_3": lambda: E.kabak(-64, R(.62, .38, .20)),
        "anbu_yu": lambda: E.havlu(64, R(.90, .87, .80), serit=R(.72, .20, .13)), "anbu_yu_2": lambda: E.havlu(-62, R(.90, .87, .80), .165, serit=R(.72, .20, .13)), "anbu_yu_3": lambda: E.havlu(58, R(.90, .87, .80), .135, serit=R(.72, .20, .13)),
        "anbu_kiri": lambda: E.kabak(64, R(.40, .43, .47), ip=R(.20, .24, .30)), "anbu_kiri_2": lambda: E.parsomen(180, R(.27, .32, .40)), "anbu_kiri_3": lambda: E.kese2(-64, R(.36, .38, .42)),
        "anbu_suna": lambda: E.parsomen(180, R(.70, .56, .33)), "anbu_suna_2": lambda: E.kabak(120, R(.68, .50, .28)), "anbu_suna_3": lambda: E.kese2(62, R(.60, .47, .28), 1.1),
        "ame_jonin": lambda: E.senbon("Right"), "kusa_jonin": lambda: (E.ot(-70), E.kese2(112, R(.45, .36, .20))), "shimo_jonin": lambda: E.parsomen(180, R(.62, .68, .74)), "taki_jonin": lambda: E.kabak(112, R(.33, .47, .40)), "tani_jonin": lambda: E.kese2(112, R(.50, .34, .20)), "yu_jonin": lambda: E.havlu(66, R(.90, .87, .80), serit=R(.72, .20, .13)),
        "taki": lambda: E.kabak(136, R(.52, .36, .21)), "kusa": lambda: E.ot(70), "tani": lambda: E.kabak(118, R(.60, .40, .22)), "suna": lambda: E.parsomen(180, R(.70, .42, .25), .160), "shinobi": lambda: E.parsomen(180, R(.30, .34, .46)), "tabibito": lambda: (E.kabak(-118, R(.58, .38, .21)), E.havlu(66, R(.84, .80, .70), .130)),
        "kenpo": lambda: E.havlu(-72, R(.90, .89, .86), .140, serit=R(.16, .16, .18)), "kage_no": lambda: E.senbon("Left"), "ronin": lambda: E.kabak(72, R(.60, .37, .18), .130), "matsuri": lambda: (E.yelpaze(166), E.kese2(76, R(.62, .16, .16), .85, R(.90, .86, .79))), "kurenai_kenpo": lambda: E.kese2(-72, R(.13, .12, .13), .95, R(.62, .14, .13)),
    }
    if k in D:
        n0 = len(G.T.parca); D[k](); print("detay", k, len(G.T.parca) - n0)
