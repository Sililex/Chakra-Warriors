"""Kanon setlerin KENDİ dosyası üstünde yenilenmesi (tasarım, renk, kesim aynı): kumaş düzelir, top omuz gövdeye iner, kenar kalınlaşır.
Yeni dikilen tek şey düz pantolon (giysi.py kalıbı, setin kendi renginde). Amblem, yelek, zırh, cübbe setin kendi ağından gelir.
python y_kanon.py <set_g> ...  → _tmp/kiyafet_bl/kanon/<set_g>.bin   sonra ayak_bak.py ayakkabıyı takar"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ozgun2 import *
from ayir import parcala, kaynat, bilesen
TEN_ = np.array([.898, .718, .576])

# set başına ayar. duz: kumaş yumuşatma turu, omuz: omuzda kumaşın bedenden en çok uzaklığı, bol: pantolon bolluğu (None = kendi ölçüsü), pant: False = pantolona dokunma, kabarik: kol kendi kabarıklığında kalır
# bu setler araca girmez: desenli / kendine has parçaları kendi modelinde kalır
KENDI = ("akatsuki", "uchiha", "nanao", "kaguya", "goken", "sennin_shugyo", "genso", "kage", "hokage", "kazekage", "mizukage", "raikage", "tsuchikage", "shugonin", "aburame", "anbu", "anbu_konoha", "anbu_kaptan", "anbu_yami", "anbu_kasumi", "anbu_wakate", "anbu_byakue", "ne", "genin", "chunin", "jonin", "suna_chunin", "suna_jonin", "kiri_chunin",
         "oinin", "uzushio", "uzushio_hime", "oto", "kurama", "joki", "shakunetsu", "suna_rojo", "nidaime_koromo", "oto_yonin", "yamanaka", "uzumaki_haha", "awa")      # ikinci sıra: denendi, eski hâlinden iyi olmadı
AYAR = dict(set_iburi=dict(duz=26), set_funato=dict(duz=26, kabarik=True), set_yogan=dict(duz=14), set_aogiri=dict(duz=0), set_iryonin=dict(duz=0))
KOL_KORU = ("joki", "hagoromo", "kurosuki", "kurama", "kiri_kunoichi", "kiri_jonin", "kumo_chunin", "kumo_jonin", "kazekiri", "jinmon", "oinin", "uzushio", "uzushio_hime", "sansho", "suna_rojo", "shakunetsu", "nidaime_koromo", "awa")
BACAK_KORU = ("kazekiri", "keimu", "iwa_kunoichi", "kurama", "uzushio", "uzushio_hime", "oinin", "kiri_jonin", "kumo_chunin", "kumo_jonin", "kiri_atki", "suna_rojo", "oto_yonin", "oto")
for a_ in ("kumo_uta", "kumo_kenshi", "kumo_chunin", "kiri_jonin"): AYAR.setdefault("set_" + a_, {})["etek_koru"] = True
for a_ in KOL_KORU: AYAR.setdefault("set_" + a_, {})["kol_koru"] = True
for a_ in BACAK_KORU: AYAR.setdefault("set_" + a_, {})["pant"] = False


def yon(v, f, n):
    """üçgen yönü dosyadaki ışık yönüyle aynı tarafa baksın"""
    return f if (K.normaller(v, f) * n).sum() > 0 else f[:, ::-1]


class Kanon(Ozgun):
    def __init__(s, sid, g):
        super().__init__(sid, g); s.ad0 = sid; s.ay_ = dict(dict(duz=12, omuz=.011, bol=None, pant=True, kabarik=False), **AYAR.get(sid, {})); o = ham.oku("%s_%s" % (sid, g), "ham"); A = s.T.P.ad; s.h = []; s.kolw_ = np.array([float("UpperArm" in a or "LowerArm" in a) for a in A])
        ix = lambda *q: [i for i, a in enumerate(A) if any(x in a for x in q)]; kolI, bacI, elI = ix("UpperArm", "LowerArm"), ix("UpperLeg", "LowerLeg"), ix("Hand", "Thumb", "Index", "Middle", "Ring", "Little")
        for p in parcala(dict(vd=o["v"], nd=o["n"], f=o["f"], c=o["c"], W=o["W"])):
            v, f, c, W, n = kaynat(p["v"], p["f"], p["c"], p["W"].astype(float), p["n"].astype(float))
            if len(f) < 4: continue
            W = K.dort(W); W = W / W.sum(1, keepdims=True); f = yon(v, f, n); r = v; v = K.lbs(v, W, s.T.MA); al = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2 * 1e4; m = np.median(c, 0); w = W.sum(0) / len(W); L = [l for l in K.donguler(f) if len(l) >= 12]
            q = dict(v=v, v0=v.copy(), f0=f, f=f, c=c, W=W, al=al, m=m, r=r, L=len(L), kol=w[kolI].sum(), bac=w[bacI].sum(), el=w[elI].sum(), ten=np.linalg.norm(m - TEN_) < .06); q["tur"] = s.tur(q); s.h.append(q)

    def tur(s, q):
        y0, y1 = q["r"][:, 1].min(), q["r"][:, 1].max(); xg = np.ptp(q["r"][:, 0])
        if q["el"] > .5: return "el"
        if q["ten"]: return "ten"
        if q["L"] == 2 and q["kol"] > .55 and q["al"] > 900 and xg > .15: return "kol"
        if q["L"] == 2 and q["bac"] > .55 and q["al"] > 2400 and y1 > s.kalca - .06 * s.o: return "bacak"
        if q["L"] == 2 and 1300 < q["al"] < 2600 and y1 < s.kalca + .14 * s.o and y0 > s.kalca - .22 * s.o and xg < .40: return "belalt"      # pantolonun kalça parçası
        return "govde" if q["al"] > 900 and q["bac"] < .75 and q["kol"] < .4 else "ek"

    # ------------------------------------------------------------ kendi parçası üstünde işlem
    def duzelt(s, q, tur):
        """yamru yumru kumaş düzelir; açık kenarın çizgisi ayrıca tek akıcı eğriye döner"""
        if len(q["v"]) < 2500: q["v"], q["f"], q["c"], q["W"] = K.bol(q["v"], q["f"], q["c"], q["W"])
        if not tur: return
        v = q["v"]; bd = np.unique(K.sinir(q["f"])); c_, m_ = q["c"][:, :3], q["m"][:3]; koyu = np.flatnonzero((np.linalg.norm(c_ - m_, axis=1) > .06) & ((c_ @ m_) / (np.linalg.norm(c_, axis=1) * np.linalg.norm(m_) + 1e-6) < .985)); sb = np.unique(np.r_[bd, koyu]).astype(int); k = ss(.004, .032, cKDTree(v[sb]).query(v)[0])[:, None] if len(sb) else 1.0; q["v"] = v + (K.duzle(v, q["f"], tur) - v) * k
        if q["L"] and q["tur"] != "govde": q["v"] = K.kenar_duz(q["v"], q["f"], sig=.008)

    def disari(s, q, pay=.0045):
        """parça alttaki yeni kumaşın dışına çıkar; iki yüzü olan parçada iki yüz aynı miktarda kayar"""
        if q["L"] == 0: return
        v = q["v"]; D = s.it(v, pay) - v
        if q["L"] == 0:
            T = cKDTree(v); b = np.linalg.norm(D, axis=1); d, i = T.query(v, k=24); m = np.where(d < .012, b[i], -1).argmax(1); D = D[i[np.arange(len(v)), m]]; L = K.komsu(q["f"], len(v))
            for _ in range(30): D = .3 * D + .7 * (L @ D)
        q["v"] = v + D

    def tenden(s, q, pay=.0065):
        """ince kol kumaşı bedenin içine girmez (altındaki koyu gövde delik gibi görünüyordu)"""
        L = K.komsu(q["f"], len(q["v"]))
        for _ in range(4):
            d, fi, w = s.T.Y.isaretli(q["v"], 8); n = nrm(s.T.Y.al(s.T.n, fi, w)); t = np.maximum(pay - d, 0)
            for _ in range(3): t = np.maximum(t, .85 * np.asarray(L @ t).ravel())
            q["v"] = q["v"] + n * t[:, None]

    def desen(s, q):
        """kumaşın başka tonda boyalı payı (nakış, bulut, bant); gölge sayılmaz"""
        c, m = q["c"][:, :3], q["m"][:3]; return float(((c @ m) / (np.linalg.norm(c, axis=1) * np.linalg.norm(m) + 1e-6) < .97).mean())

    def ortulu_sil(s, p, q, pay=.016):
        """dikilen gömleğin yelek / pelerin altında kalan (ya da hafifçe dışına taşan) yüzleri atılır; kol kesiğinin çevresi durur"""
        Yq = K.Yuzey(q["v"], q["f"]); _, fi, w, _ = s.T.Y.yakin(p["v"]); n = nrm(s.T.Y.al(s.T.n, fi, w)); dis = np.isfinite(Yq.isin(p["v"], n, .06)[0]); t = Yq.isin(p["v"], -n, .016)[0]; tas = np.isfinite(t) & ~dis; ort = dis | tas      # üstünde gerçekten kumaş var mı: ışınla
        if not ort.any(): return
        ic = ort if ort.all() else ort & (cKDTree(p["v"][~ort]).query(p["v"])[0] > pay); p["v"] = p["v"] - n * np.where(tas & ~ic, np.where(np.isfinite(t), t, 0) + .0025, 0)[:, None]; m = ~ic[p["f"]].all(1)
        if m.all(): return
        k = np.unique(p["f"][m]); y = np.full(len(p["v"]), -1); y[k] = np.arange(len(k)); N_ = len(p["v"])
        for x in ("v", "n", "c", "W"):
            if p.get(x) is not None and len(p[x]) == N_: p[x] = p[x][k]
        p["f"] = y[p["f"][m]]

    def omuz_indir(s, q):
        """top gibi duran omuz başı gövde kumaşının hizasına iner; dirseğe doğru kendi bolluğuna döner"""
        sd = "Left" if q["v"][:, 0].mean() > 0 else "Right"; L_ = K.komsu(q["f"], len(q["v"])); v = q["v"]; olc = lambda v: float(np.percentile(s.T.Y.isaretli(v[s.T.kol_t(v, sd)[0] < .30], 8)[0], 90) * 1000)
        if (s.T.kol_t(v, sd)[0] < .30).sum() < 20: return
        once = olc(v); genis = .060 if s.ay_["kabarik"] else .024
        for tur in range(10):
            t = s.T.kol_t(v, sd)[0]; d, fi, w = s.T.Y.isaretli(v, 8); n = nrm(s.T.Y.al(s.T.n, fi, w)); lim = (s.ay_["omuz"] + genis * ss(.22, .80, t)) * s.o; x = np.where(d > lim, (lim - d) * .9 * ss(1.15, .60, t), np.maximum(.0070 - d, 0))
            for _ in range(2): x = .5 * x + .5 * (L_ @ x)
            v = v + n * x[:, None]; v = K.duzle(v, q["f"], 1) if tur < 8 else v
        q["v"] = v; print("omuz %s: bedenden %.0f mm -> %.0f mm" % (sd, once, olc(v)))

    def altina(s, q, Yn, pay=.0045):
        """dikilen kolun altında kalan ten / iç kol kumaşın içinde kalır (kumaştan leke gibi çıkmaz)"""
        L = K.komsu(q["f"], len(q["v"]))
        for _ in range(3):
            a, fi, w, D = Yn.yakin(q["v"]); n = nrm(Yn.al(Yn.n, fi, w)); r = q["v"] - a; h = (r * n).sum(1); yan = np.linalg.norm(r - n * h[:, None], axis=1); t = np.where((yan < .003) & (h < .05), np.maximum(h + pay, 0), 0); t = np.maximum(t, .8 * np.asarray(L @ t).ravel()); q["v"] = q["v"] - n * t[:, None]

    def gomlek_al(s, p, q, pay=.0035, yol=9):
        """dikilen gömlek üst kumaşın altında akıcı biçimde kalır: taşan yer içeri alınır, çevresi yumuşak iner (tırtıklı dikiş olmaz)"""
        Yq = K.Yuzey(q["v"], q["f"]); L = K.komsu(p["f"], len(p["v"]))
        for _ in range(4):
            v = p["v"]; _, fi, w, _ = s.T.Y.yakin(v); n = nrm(s.T.Y.al(s.T.n, fi, w)); t = Yq.isin(v - n * .020, n, .040)[0]; t = np.where(np.isfinite(t), np.maximum(.020 + pay - t, 0), 0); t = np.minimum(t, .020)
            for _ in range(yol): t = np.maximum(t, .90 * np.asarray(L @ t).ravel())
            for _ in range(3): t = np.maximum(t, .5 * t + .5 * np.asarray(L @ t).ravel())
            p["v"] = v - n * t[:, None]

    def yama_ust(s, q):
        if q["al"] > 900 or len(q["v"]) != len(q["v0"]): return
        if getattr(s, "_ya", None) is None:
            H = [x for x in s.h if x["tur"] in ("govde", "kol", "bacak")]; P = [p for p in s.T.parca if p["ad"].split("_")[0].rstrip("0123456789") in ("govde", "kol", "bacak", "kolust", "pant")]
            if not H or not P: s._ya = False; return
            bir = lambda L_: K.Yuzey(np.concatenate([v for v, _ in L_]), np.concatenate([f + k for (_, f), k in zip(L_, np.cumsum([0] + [len(v) for v, _ in L_]))])); s._ya = bir([(x["v0"], x["f0"]) for x in H]), bir([(p["v"], p["f"]) for p in P])
        if not s._ya: return
        for _ in range(4):
            if len(q["v"]) > 150 or np.linalg.norm(q["v"][q["f"][:, 0]] - q["v"][q["f"][:, 1]], axis=1).max() < .008: break
            q["v"], F_, q["c"], q["W"], q["v0"] = K.bol(q["v"], q["f"], q["c"], q["W"], q["v0"]); q["f"] = q["f0"] = F_
        E, S = s._ya; a, fi, w, u = E.yakin(q["v0"])
        if np.median(u) > .010: return
        n = nrm(E.al(E.n, fi, w)); h0 = ((q["v0"] - a) * n).sum(1); acik = ~np.isfinite(E.isin(q["v0"] + n * .0015, n, .05)[0])
        if acik.mean() < .5: return
        t = S.isin(q["v"] + n * .014, -n, .028)[0]; h = np.where(np.isfinite(t), t - .014, 9); k = np.where(np.isfinite(t) & acik, np.maximum(np.clip(h0, .0012, .006) - h, 0), 0); L = K.komsu(q["f"], len(k))
        for _ in range(4): k = np.maximum(k, .92 * np.asarray(L @ k).ravel())
        q["v"] = q["v"] + n * np.minimum(k, .014)[:, None]

    def kol_bos(s):
        """hiçbir parçanın örtmediği kol bölümüne ten konur (oyun giysi altındaki kolu gizliyor, orada boşluk görünüyordu)"""
        P = np.concatenate([p["v"] for p in s.T.parca])
        for sd, y_ in Y.YON.items():
            t, d = s.T.kol_t(P, sd); t = t[(P[:, 0] * y_ > .08) & (d < .11)]; b = np.arange(.05, 1.90, .05); bos = np.array([(np.abs(t - x) < .06).sum() < 6 for x in b])
            if bos.sum() < 4: continue
            i = np.flatnonzero(bos); t0, t1 = -.02, b[i[-1]] + .10; v, f, W, n = K.kes(s.T.v, s.T.f, np.where((s.T.v[:, 0] * y_ > .1) & (s.T.kolW > .3), np.minimum(s.T.kol_t(s.T.v, sd)[0] - max(t0, -.02), min(t1, 1.99) - s.T.kol_t(s.T.v, sd)[0]) * .2, -1), s.T.W, s.T.n); s.T.ekle("ten", v + nrm(n) * .0006, f, TEN, W, nrm(n)); print("boş kola ten: %s %.2f-%.2f" % (sd, t0, t1))

    def ekle_tasi(s, q, E, D):
        """biye / bağcık / yama: üstünde durduğu kumaş ne kadar kaydıysa o kadar kayar"""
        a, fi, w, u = E.yakin(q["v"]); T = E.al(D, fi, w) * ss(.05, .02, u)[:, None]; L = K.komsu(q["f"], len(T))
        for _ in range(2): T = .5 * T + .5 * (L @ T)
        q["v"] = q["v"] + T

    def kol_dik(s, cift, kat):
        """ayrı duran iki kol yerine omuzdan kesintisiz gömlek: boy, bolluk ve renk setin kendi kolundan ölçülür, gövdesi üst giysinin altında kalır"""
        T, o = s.T, s.o; tt, dd = [], []
        for q in cift: sd = "Left" if q["v"][:, 0].mean() > 0 else "Right"; tt.append(T.kol_t(q["v"], sd)[0]); dd.append(T.Y.isaretli(q["v"], 8)[0])
        t, d = np.concatenate(tt), np.concatenate(dd); t1 = float(np.mean([np.percentile(x, 99) for x in tt])); b = np.linspace(.25, t1, 14); h = (b[1] - b[0]) * .75; of = g1(np.array([np.median(d[np.abs(t - x) < h]) if (np.abs(t - x) < h).sum() > 5 else np.nan for x in b]), .8, mode="nearest"); of = np.where(np.isfinite(of), of, np.nanmedian(of)); s.t1 = t1; s.krenk = getattr(s, "krenk", []) + [np.mean([q["m"][:3] for q in cift], 0)]; tb = .0060 + .0032 * kat; of = np.maximum(of, tb); renk = np.mean([q["m"][:3] for q in cift], 0)
        def alan(p):
            d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); k = ss(.02, .55, t) * kw; return d - (tb * (1 - k) + np.interp(t, b, of) * k) + .3 * kw * ss(t1 + .12, t1 + .22, t)
        v, f = K.sdf_ag(alan, [-.62, s.kalca - .16, -.26], [.62, 1.44 * o, .26], h=.0098, yum=1.2, duz=5); v, f = K.kes(v, f, s.boyun + .010 * o - v[:, 1] - .40 * (v[:, 2] - s.j["Neck"][2])); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .205 * o, v[:, 1] - s.kalca - .10 * o, .05)); v, f = s.kol_kes(v, f, -9, t1); v, f = K.en_buyuk(v, f)[:2]; v = K.kenar_duz(v, f)
        W = K.agirlik(v, f, T.Y, T.W, 14); V2, F2, src, ast = K.kenarla(v, f, .0030, .014, adim=3); c = s.boya(v, f, renk)[src]; T.ekle("kolust%d" % kat, V2, F2, np.where((ast > .5)[:, None], c * .72, c), W[src]); s.hedef["kolust%d" % kat] = 5200; s.yuzey(v, f, W); print("kol dikildi: boy %.2f bolluk mm %s" % (t1, (of * 1000).astype(int)[::3])); return K.Yuzey(v, f)

    def oturt(s, q, E, Yy):
        """yama / bant: eski pantolondaki yüksekliğiyle yeni pantolona taşınır"""
        a, fi, w, D = E.yakin(q["v"])
        if np.median(D) > .03: return
        n0 = nrm(E.al(E.n, fi, w)); h = ((q["v"] - a) * n0).sum(1)
        if np.percentile(h, 80) < .0006: q["dikili"] = True; print("gizli bant atıldı %.0f cm2" % q["al"]); return
        h = np.maximum(h, max(.0008, .55 * float(np.percentile(h, 60)))); b, fi, w, _ = Yy.yakin(a); h2 = h + .0006; T = b + nrm(Yy.al(Yy.n, fi, w)) * h2[:, None] - q["v"]; L = K.komsu(q["f"], len(T))
        for _ in range(3): T = .5 * T + .5 * (L @ T)
        q["v"] = q["v"] + T

    def ver(s, ad, q, kal=.0036, ic=.014):
        """parçayı listeye koyar: açık kenar kıvrılıp kalınlaşır, renk setin kendi rengi, üstüne kıvrım gölgesi"""
        v, f, c, W = q["v"], q["f"], q["c"][:, :3], q["W"]; ana = c * .45 + q["m"][:3] * .55 if np.linalg.norm(c - q["m"][:3], axis=1).mean() < .10 else c
        if (q["tur"] == "kol" and s.ay_.get("kol_koru")) or (q["tur"] in ("bacak", "belalt") and not s.ay_["pant"]) or q.get("etek") or q.get("icte"): s.T.ekle(ad + "_h", v, f, c, W)
        elif q["L"] and q["al"] > 250: V, F, src, ast = K.kenarla(v, f, kal, ic, haric=lambda P: len(P) < 12 or (s.ekA is not None and np.median(s.ekA.query(P)[0]) < .012)); b = s.boya(v, f, ana)[src]; ayni = q["tur"] == "govde" and any(np.linalg.norm(r_ - q["m"][:3]) < .10 for r_ in getattr(s, "krenk", [])); kk = (W[src] @ s.kolw_ > .12) & (V[:, 1] > s.kalca + .22 * s.o) if ayni else np.zeros(len(V), bool); s.T.ekle(ad, V, F, np.where(kk[:, None] & (ast > .5)[:, None], b, np.where((ast > .5)[:, None], b * .68, b)), W[src])
        else: s.T.ekle(ad, v, f, s.boya(v, f, ana) if len(v) > 200 and q["L"] else c, W)
        if q["al"] > 250: s.yuzey(v, f, W)

    # ------------------------------------------------------------ akış
    def kur(s):
        A = s.ay_; B = [q for q in s.h if q["tur"] == "bacak"]; say = {}
        for q in s.h: say[q["tur"]] = say.get(q["tur"], 0) + 1
        ad = "%s_%s" % (s.ad0, s.g)
        if os.path.exists(ham.R + "yenile2/" + ad + ".bin"):
            Ty = cKDTree(ham.oku(ad, "yenile2")["v"].astype(float))
            for q in s.h:
                if q["tur"] == "ek" and q["bac"] > .5 and q["al"] > 60 and np.median(Ty.query(q["r"])[0]) > .004: q["dikili"] = True
            y2 = ham.oku(ad, "yenile2"); To = cKDTree(ham.oku(ad, "ham")["v"].astype(float)); v2 = y2["v"].astype(float); m = (To.query(v2)[0] > .0025) & (v2[:, 1] < s.kalca - .10 * s.o) & (v2[:, 1] > s.ay); _, iv = np.unique(np.round(v2 / 2e-5).astype(np.int64), axis=0, return_inverse=True); iv = iv.ravel(); from_ = bilesen(np.zeros((iv.max() + 1, 3)), iv[y2["f"]])[1][iv]; pay_ = np.bincount(from_, m) / np.maximum(np.bincount(from_), 1); ten_ = np.array([np.linalg.norm(np.median(y2["c"][from_ == i, :3], 0) - TEN_) > .07 and np.ptp(v2[from_ == i, 1]) < .20 for i in range(len(pay_))]); f2 = y2["f"][((pay_ > .55) & ten_)[from_][y2["f"]].all(1)]
            if len(f2) > 200: u, f3 = np.unique(f2, return_inverse=True); W2 = K.dort(y2["W"][u].astype(float)); W2 = W2 / W2.sum(1, keepdims=True); s.sargi_ = (K.lbs(v2[u], W2, s.T.MA), f3.reshape(-1, 3), y2["c"][u, :3], W2); print("yeni sargı alındı", len(f2))
        yeni = A["pant"] and len(B) == 2 and max(s.desen(q) for q in B) < .05
        if yeni:
            E = K.Yuzey(np.concatenate([q["v0"] for q in B]), np.concatenate([B[0]["f"], B[1]["f"] + len(B[0]["v0"])])); v = E.v; pa = float(np.mean([np.percentile(q["v"][:, 1], 1) for q in B])); m = (v[:, 1] > s.diz + .05) & (v[:, 1] < s.diz + .24 * s.o); d = s.T.Y.isaretli(v[m], 8)[0]; bol = float(np.clip(np.median(d) / s.o - .012, .002, .034)) if A["bol"] is None else A["bol"]
            alt = getattr(s, "sargi_", None) is not None or any(q["tur"] == "ek" and q["bac"] > .55 and q["al"] > 60 and not q.get("dikili") and q["v"][:, 1].min() < s.ay + .20 * (s.diz - s.ay) for q in s.h); pa = max(pa, s.ay + (.30 if alt else .06) * (s.diz - s.ay)); s.pantolon(np.mean([q["m"][:3] for q in B], 0), pa, bol); print("pantolon paça %.2f bolluk %.3f" % (pa, bol)); Yy = s.pant[3]
            for q in s.h:
                if q.get("dikili"): continue
                if q["tur"] == "ek" and q["bac"] > .55 and q["v"][:, 1].min() < pa - .03: s.altina(q, Yy); q["yerli"] = True
                elif q["tur"] == "ek" and q["bac"] > .55 and q["al"] < 1200: s.oturt(q, E, Yy)
                elif q["tur"] == "ten" and q["bac"] > .5: s.altina(q, Yy)
        if not yeni and getattr(s, "sargi_", None) is not None:
            ust = float(np.percentile(s.sargi_[0][:, 1], 98)) - .012
            for q in B:
                q["v"], q["f"], q["W"], q["c"] = K.kes(q["v"], q["f"], q["v"][:, 1] - ust, q["W"], q["c"]); q["v0"], q["f0"] = q["v"].copy(), q["f"]
        for q in s.h:
            if q["tur"] == "kol": t = s.T.kol_t(q["v"], "Left" if q["v"][:, 0].mean() > 0 else "Right")[0]; q["bas"] = float(np.percentile(t, 3)); q["dis"] = float(np.median(s.T.Y.isaretli(q["v"], 8)[0]))
        CK = sorted([q for q in s.h if q["tur"] == "kol" and q["bas"] < .35 and not A.get("kol_koru") and s.desen(q) < .05], key=lambda q: q["dis"]); kat = 0
        while len(CK) >= 2:                                                                          # içteki çift önce dikilir
            q = CK.pop(0); es = next((x for x in CK if x["v"][:, 0].mean() * q["v"][:, 0].mean() < 0 and np.linalg.norm(x["m"] - q["m"]) < .10), None)
            if es is None: continue
            CK = [x for x in CK if x is not es]; Yn = s.kol_dik((q, es), kat); kat += 1; Ek = K.Yuzey(np.concatenate([q["v0"], es["v0"]]), np.concatenate([q["f0"], es["f0"] + len(q["v0"])])); q["dikili"] = es["dikili"] = True
            ag = []; sm = np.mean([q["m"][:3], es["m"][:3]], 0)
            for x in s.h:
                if (x["tur"] in ("ten", "kol") or (x["tur"] == "ek" and x["al"] > 500 and np.ptp(x["v"][:, 1]) > .16)) and not x.get("dikili") and x["kol"] > .4: s.altina(x, Yn); x["yerli"] = x["tur"] == "ek"
                if x["tur"] != "ek" or x["kol"] < .5 or x.get("yerli"): continue
                t = s.T.kol_t(x["v"], "Left" if x["v"][:, 0].mean() > 0 else "Right")[0]
                if x["L"] and 120 < x["al"] < 720 and np.ptp(x["v"][:, 2]) > .05 and abs(np.median(t) - s.t1) < .14: ag.append(x); x["dikili"] = True      # kol ağzını saran şerit ve astarı
                elif np.median(Ek.yakin(x["v"])[3]) < .012: s.oturt(x, Ek, Yn); x["yerli"] = True
            if len(ag) > 4:
                for x in ag: x["dikili"] = False; s.oturt(x, Ek, Yn); x["yerli"] = True
                ag = []
            ag = [x for x in ag if np.linalg.norm(x["m"][:3] - sm) > .07 and x["m"][:3].max() > .15]
            if ag:
                C_ = np.concatenate([x["c"][:, :3] for x in ag]); u = np.ptp(C_, axis=1) + .3 * np.linalg.norm(C_ - sm, axis=1); r = np.median(C_[u >= np.percentile(u, 75)], 0); print("manşet şeridi", np.round(r, 2))
                for l in K.donguler(Yn.f):
                    if len(l) > 12 and np.abs(Yn.v[l][:, 0]).min() > .13: vv, ff, _ = Y.serit(Yn, Yn.v[l], .0105 * s.o, .0046, True, yum=2.0); s.giy("biye", vv, ff, r)
        for q in s.h:
            if q["tur"] == "kol" and not q.get("dikili"): (None if A.get("kol_koru") else (s.duzelt(q, max(4, A["duz"] // 2)), s.tenden(q)))
        GV = [q for q in s.h if q["tur"] == "govde"]
        for q in GV:                                                                                 # başka gövde kumaşının altında kalan iç gömlek ve pileli etek kendi hâlinde durur
            o_ = [x for x in GV if x is not q and x["al"] > .6 * q["al"]]; q["etek"] = bool(A.get("etek_koru")) and q["v0"][:, 1].max() < s.kalca + .16 * s.o
            if not o_: continue
            _, fi, w, _ = s.T.Y.yakin(q["v0"]); n = nrm(s.T.Y.al(s.T.n, fi, w)); t = np.min([K.Yuzey(x["v0"], x["f0"]).isin(q["v0"], n, .05)[0] for x in o_], 0); q["icte"] = q["L"] > 0 and float(np.isfinite(t).mean()) > .55
        for q in s.h:
            if q["tur"] == "govde" and (q.get("icte") or q.get("etek")): continue
            if q["tur"] == "govde" and q["L"]: s.duzelt(q, A["duz"])
            elif q["tur"] == "bacak" and not yeni and A["pant"]: s.duzelt(q, 6)
        H = [q for q in s.h if q["tur"] in ("govde", "kol") and not q.get("dikili")]
        if H:
            k = np.cumsum([0] + [len(q["v0"]) for q in H]); E = K.Yuzey(np.concatenate([q["v0"] for q in H]), np.concatenate([q["f0"] + a for q, a in zip(H, k)])); D = np.concatenate([q["v"][:len(q["v0"])] - q["v0"] for q in H])
            for q in s.h:
                if q["tur"] == "ek" and not q.get("yerli") and not (yeni and q["bac"] > .55 and q["al"] < 1200): s.ekle_tasi(q, E, D)
        X = [q["v"] for q in s.h if q["tur"] == "ek" and len(q["v"]) > 40]; s.ekA = cKDTree(np.concatenate(X)) if X else None
        for p in [p for p in s.T.parca if p["ad"].startswith("kolust") or p["ad"] in ("pant", "yan")]:
            for q in s.h:
                ust_ = p["ad"].startswith("kolust")
                if (q["tur"] == "govde" and (not ust_ or q["kol"] > .02)) or (ust_ and q["tur"] == "ek" and q["al"] > 300 and q["kol"] < .5 and q["v"][:, 1].min() > s.kalca + .25 * s.o): s.gomlek_al(p, q)
                if q["tur"] == "govde": s.ortulu_sil(p, q, .016 if p["ad"].startswith("kolust") else .045)
        s.T.parca[:] = [p for p in s.T.parca if len(p["f"])]
        for p in s.T.parca:
            if p.get("n") is not None and (p["ad"].startswith("kolust") or p["ad"] in ("pant", "yan")): p["n"] = K.normaller(p["v"], p["f"])
        for t in ("ten", "belalt", "bacak", "kol", "govde", "ek", "el"):
            for q in s.h:
                if q["tur"] == t == "ek" and not q.get("dikili"): s.yama_ust(q)
                if q["tur"] == t and not q.get("dikili") and not (yeni and t in ("bacak", "belalt")): s.ver({"govde": "govde", "kol": "kol", "ten": "ten"}.get(t, t), q)
        if getattr(s, "sargi_", None):
            v, f, c, W = s.sargi_; q = dict(v=v, f=f, L=1)
            if yeni: s.altina(q, Yy, .003)
            s.T.ekle("sargi", q["v"], f, c, W)
        s.kol_bos(); [s.ten_kol(*A["kol_ten"]) for _ in range(1) if A.get("kol_ten")]; s.hedef.update(govde=9000, kol=2200); return say


if __name__ == "__main__":
    os.makedirs(os.path.join(K.TMP, "kanon"), exist_ok=True)
    for a in [x for x in sys.argv[1:] if x[4:-2] not in KENDI and x != "set_nekomata_f"]: G = Kanon(a[:-2], a[-1]); say = G.kur(); G.yaz(a[:-2], "kanon"); print("BITTI", a, say, "üçgen", sum(len(p["f"]) for p in G.T.parca))
