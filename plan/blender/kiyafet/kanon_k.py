"""Kanon setler için ortak parçalar (y_akatsuki.Akatsuki üstüne): kumaşa oturan her şekil (kanji, Uchiha yelpazesi, arma, şerit) ayrı ince kat,
kumaşla birlikte oynar. Şekil 2B işaretli uzaklık işleviyle verilir (birim: boy; içi < 0)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from y_akatsuki import *
import ham
from y_akatsuki import Akatsuki
import cv2
from scipy.ndimage import map_coordinates

_GLYPH = {}


def yazi_sdf(ch, font="C:/Windows/Fonts/YuGothB.ttc", kalin=0):
    """bir harfin işaretli uzaklığı: harf yüksekliği 2 birim (-1..1), içi < 0"""
    if (ch, font, kalin) not in _GLYPH:
        from PIL import Image as I_, ImageDraw as D_, ImageFont as F_
        N = 320; im = I_.new("L", (N, N), 0); D_.Draw(im).text((N / 2, N / 2), ch, fill=255, font=F_.truetype(font, int(N * .78)), anchor="mm"); a = (np.array(im) > 127).astype(np.uint8)
        if kalin: a = cv2.dilate(a, np.ones((kalin, kalin), np.uint8))
        ys, xs = np.nonzero(a); h = max(ys.max() - ys.min(), xs.max() - xs.min()) / 2; cy, cx = (ys.max() + ys.min()) / 2, (xs.max() + xs.min()) / 2
        d = cv2.distanceTransform(1 - a, cv2.DIST_L2, 5) - cv2.distanceTransform(a, cv2.DIST_L2, 5); _GLYPH[(ch, font, kalin)] = (d / h, cy, cx, h)
    d, cy, cx, h = _GLYPH[(ch, font, kalin)]
    return lambda u, w: map_coordinates(d, [cy - w * h, cx + u * h], order=1, mode="nearest")


def daire(x, y, r): return lambda u, w: np.hypot(u - x, w - y) - r
def kutu(x, y, a, b): return lambda u, w: np.maximum(np.abs(u - x) - a, np.abs(w - y) - b)
def birlesim(*F): return lambda u, w: np.min([f(u, w) for f in F], 0)
def kesisim(*F): return lambda u, w: np.max([f(u, w) for f in F], 0)
def fark(a, b): return lambda u, w: np.maximum(a(u, w), -b(u, w))


# Uchiha yelpazesi (uchiwa): üstte kırmızı, altta beyaz yarım daire, beyaz sap
UCHIHA_K = kesisim(daire(0, .30, .62), lambda u, w: .30 - w + .0 * u)
UCHIHA_B = birlesim(kesisim(daire(0, .30, .62), lambda u, w: w - .30), kutu(0, -.55, .10, .26))


class Kn(Akatsuki):
    _pa = None; _bten = False
    def __init__(s, sid, g): super().__init__(sid, g); s._g = g
    def eski_paca(s):
        """oyundaki eski kıyafette bacağı kumaşın örttüğü en alt yer (dizden aşağı, kumaş tenden baskın kaldıkça); okunamazsa None"""
        try: x = ham.oku(s.sid + "_" + s._g, "ham")
        except Exception: return None
        v = x["v"]; c = x["c"][:, :3].astype(float); ten = (c[:, 0] > c[:, 2] * 1.32) & (c[:, 0] > .62) & (c[:, 1] > c[:, 2] * 1.02); leg = np.abs(v[:, 0]) > .03; alt_ = None
        for y in np.arange(s.diz, s.ay - .001, -.015):
            m = leg & (np.abs(v[:, 1] - y) < .008); kn, tn = (m & ~ten).sum(), (m & ten).sum()
            if kn == 0 and tn == 0: continue
            if kn < 1.5 * tn: break
            alt_ = y
        return alt_
    def alt(s, ic, pant, kol=0, sargi=SARGI, pa=.40, bol=.010, kilif=False, yaka=.036, hak=None):
        if sargi is None and hak is None:                                  # sargısız paça: oyundaki eski paça boyu (tayt / uzun pantolon dizde bitmesin)
            e = s.eski_paca(); y0 = s.ay + pa * (s.diz - s.ay)
            if e is not None and abs(e - y0) > .045 * s.o: pa2 = float(np.clip((e - s.ay) / (s.diz - s.ay), .02, 1.0)); print("paça eskisine göre %.2f -> %.2f" % (pa, pa2)); pa = pa2
        y = super().alt(ic, pant, kol, sargi, pa, bol, kilif, yaka, hak)
        if sargi is None and hak is None: s._pa = y                      # sargısız paça: altı çıplak baldır
        return y
    def ust(s, ad, renk, koyu, etek, *a, **k):
        """dik yakada ön açıklık (ac) yok sayılıyordu: açık önlü dik yakalı ceket = açık kesim + ayrı dik yaka"""
        y = a[0] if a else k.get("yaka", "capraz"); ac = k.get("ac")
        if y == "dik" and ac is not None and max(ac) >= .04:
            dk = k.pop("dik", .030); a = ("acik",) + tuple(a[1:]); k.pop("yaka", None)
            n0 = len(s.T.parca)
            try: r = super().ust(ad, renk, koyu, etek, *a, **k)
            except ValueError: del s.T.parca[n0:]; print("acik kesim olmadi, kapali", ad); k.pop("ac", None); k.pop("eri", None); r = super().ust(ad, renk, koyu, etek, "dik", *a[1:], dik=dk, **k); s._kum = (s.v, s.f); return r
            s._kum = (s.v, s.f)
            if dk > .015: s.yaka(renk, np.asarray(koyu, float), h=dk + .025, gap0=.10 + ac[0] * 2.5, gap1=.28 + ac[0] * 3, flare=.01)
            s.v, s.f = s._kum; return r
        n0 = len(s.T.parca)
        try: r = super().ust(ad, renk, koyu, etek, *a, **k)
        except ValueError:
            if y != "acik": raise
            del s.T.parca[n0:]; print("acik kesim olmadi, kapali", ad); k.pop("ac", None); k.pop("eri", None); r = super().ust(ad, renk, koyu, etek, "dik", *a[1:], **k)
        s._kum = (s.v, s.f); return r

    def kumas(s):
        """son giysinin kendi yüzeyi (atkı / yaka / kemer s.v'yi değiştirse de arma buna oturur)"""
        if getattr(s, "_kum", None) is not None: return s._kum
        if getattr(s, "v", None) is not None: return s.v, s.f
        return s.yuzey_ad("ic")                                            # henüz dış giysi yok: içlik

    def manset(s, renk, t=1.80, en=.030, kal=.0050, tuy=0.0, yanlar=("Left", "Right"), ad="manset"):
        try: return super().manset(renk, t, en, kal, tuy, yanlar, ad)
        except (IndexError, ValueError): print("manset yerine kolluk"); s.kolluk(renk, max(t - en * 2, 1.0), min(t + en * 2, 1.97), (), yanlar)   # son kat kolsuz: kol ağzı bandı içliğe
    def cizgi(s, A_deg, Y, *a, **k):
        try: return super().cizgi(A_deg, Y, *a, **k)
        except ValueError: print("cizgi atlandi (acik onde)")      # açık önün boşluğuna denk gelen çizgi yok sayılır

    def kol_sargi(s, renk=None, t0=1.15, t1=1.97, tur=8, yanlar=("Left", "Right"), pay=.0052):
        renk = SARGI if renk is None else renk
        try: return super().kol_sargi(renk, t0, t1, tur, yanlar, pay)
        except ValueError:                                               # kolun üstünde kol var: sargı kolluk + halka şeritle
            print("kol sargisi kolluk oldu"); s.kolluk(renk, t0, t1, (), yanlar); [s.kol_serit(("kolluk",), t, np.asarray(renk, float) * .72, .008) for t in np.linspace(t0 + .04, t1 - .04, max(3, tur))]

    def yama(s, aci, y, w, h, renk, iplik=None, adet=5):
        try: return super().yama(aci, y, w, h, renk, *(() if iplik is None else (iplik,)), adet=adet)
        except ValueError:                                               # son giysinin dışında (dizde / pantolonda): yama pantolona basılır
            yz = s.yuzey_ad("pant") if y < s.kalca else s.yuzey_ad("ic"); p = np.array([np.sin(np.radians(aci)) * .5, y, s.j["Neck"][2] + np.cos(np.radians(aci)) * .5])
            print("yama pantolona"); s.desen(p, max(w, h) * .6, lambda u, v_: np.maximum(np.abs(u) - w / max(w, h), np.abs(v_) - h / max(w, h)), renk, ad="desen", yuzey=yz)

    def uyluk_bant(s, sd, ts, en, renk, kal=.0036, egim=.04):
        return super().uyluk_bant(sd, (ts,) if np.isscalar(ts) else ts, en, renk, kal, egim)
    def ten_bacak(s, y0, y1):
        if y0 < s.diz: s._bten = True
        return super().ten_bacak(y0, y1)
    def yaz(s, ad, klasor):
        if s._pa is not None and not s._bten and s._pa > s.ay + .06 * s.o: s.ten_bacak(s.ay + .02 * s.o, s._pa + .03 * s.o); print("baldır teni eklendi")
        return super().yaz(ad, klasor)
    def desen(s, p, boy, sdf, renk, kenar=None, kenar_en=.006, ad="desen", tum=True, pay=.0045, aci=0.0, ayna=False, yuzey=None, kal=.0016, bol=2):
        """sdf (birim boy) şeklini p noktasına en yakın kumaş yüzeyine keser; kenar: çevre şeridinin rengi"""
        o = s.o; v0, f0 = yuzey if yuzey is not None else s.kumas(); Yc = K.Yuzey(v0, f0); c, fi, w, _ = Yc.yakin(np.atleast_2d(p)); c = c[0]; n = nrm(Yc.al(K.normaller(v0, f0), fi, w))[0]
        X_ = nrm(np.cross(UP, n)[None])[0]; Y_ = np.cross(n, X_); ca, sa = np.cos(np.radians(aci)), np.sin(np.radians(aci)); X2, Y2 = X_ * ca + Y_ * sa, -X_ * sa + Y_ * ca
        if ayna: X2 = -X2
        sz = boy * o; nv = K.normaller(v0, f0); v = v0 + nv * pay; d = v - c; u, ww, h = d @ X2 / sz, d @ Y2 / sz, d @ n
        ok = (np.abs(h) < .07 * o) & ((nv * n).sum(1) > .25) & (np.maximum(np.abs(u), np.abs(ww)) < 1.6)
        fq = f0[ok[f0].all(1)]
        if not len(fq): print("DESEN YOK", ad); return
        uq0, F0 = np.unique(fq, return_inverse=True); v, f1 = v[uq0], F0.reshape(-1, 3)
        for _ in range(bol): v, f1 = K.bol(v, f1)
        d = v - c; u, ww = d @ X2 / sz, d @ Y2 / sz; vv, ff = K.kes(v, f1, -sdf(u, ww) * sz); L = [x for x in s._adalar(ff, len(vv)) if len(x) > 6]
        if not L: print("DESEN YOK", ad); return
        if not tum: L = [max(L, key=len)]
        F_ = np.concatenate(L); uq, F2 = np.unique(F_, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0012)
        W = Y.agirlik_kop(s.T, vv, s.kv, s.kW); renk = np.asarray(renk, float); V2, F3, src, ast = K.kenarla(vv, ff, kal, .003); s.T.ekle(ad, V2, F3, np.where((ast > .6)[:, None], renk * .7, s.boya(vv, ff, renk, .4, .008)[src]), W[src])
        if kenar is not None:
            Yq = K.Yuzey(vv, ff)
            for l in K.donguler(ff):
                if len(l) > 10: q, g_, _ = Y.serit(Yq, vv[l], kenar_en * o, .0026, True, yum=1.2); s.giy(ad + "k", q, g_, np.asarray(kenar, float))
        s.hedef.update({ad: 900, ad + "k": 500})

    def kol_serit(s, adlar, t, renk, en=.035):
        """kolda halka şerit (üst kol ekseninde t: 0 omuz, 1 dirsek); kol_bandi ise t'den aşağısını boyar"""
        s.renkle(adlar, lambda v: np.maximum(*[np.where(s.kolda(v, sd) & (v[:, 0] * y_ > .1), en - np.abs(s.T.kol_t(v, sd)[0] - t), -.2) for sd, y_ in Y.YON.items()]), renk)

    def kese(s, renk, aci=205, boy=1.0):
        """kese kemerden asılır: kemer yoksa önce ince kemer"""
        if not hasattr(s, "bP"): s.kemer(np.asarray(renk, float) * .8, .018)
        return super().kese(renk, aci, boy)

    def kanji(s, ch, p, boy, renk, **k):
        """sırttaki kanji (Kage cübbesi 火 風 水 雷 土 影, ...)"""
        s.desen(p, boy, yazi_sdf(ch, kalin=k.pop("kalin", 3)), renk, ad=k.pop("ad", "kanji"), **k)

    def uchiha(s, p, boy, kirmizi=R(.72, .10, .10), beyaz=R(.92, .91, .88), **k):
        s.desen(p, boy, UCHIHA_K, kirmizi, ad="uchiha", **k); s.desen(p, boy, UCHIHA_B, beyaz, ad="uchihab", **k)

    def serit_y(s, y, renk, en=.012, kal=.0024, ad="serit", a0=-180, a1=180):
        """cübbeyi yatay saran şerit (etek ucu üstü çizgiler): kumaşın kendi yüzeyine ışınla oturur"""
        v0, f0 = s.kumas(); Yc = K.Yuzey(v0, f0); k = (a1 - a0) >= 359; A = np.radians(np.linspace(a0, a1, 160, endpoint=not k)); d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1)
        cz = s.j["Neck"][2] * .5; O = np.c_[d[:, 0] * .8, np.full(len(A), y), d[:, 2] * .8 + cz]; t = Yc.isin(O, -d, 1.2)[0]; ok = np.isfinite(t)
        if ok.sum() < 10: print("SERIT YOK", y); return
        P = O[ok] - d[ok] * t[ok, None]; vv, ff, _ = Y.serit(Yc, P, en * s.o, max(kal, .0022), k and ok.all(), yum=1.5); s.giy(ad, vv, ff, np.asarray(renk, float)); s.hedef[ad] = 500

    def yaka(s, renk_dis, renk_ic, h=.135, gap0=.10, gap1=.42, kal=.0050, flare=.032, biye=None):
        """yaka_dik'in renkli hâli (Kazekage / Raikage / Uchiha / Akatsuki)"""
        global SIYAH, KIRMIZI, KIRK
        import y_akatsuki as YA
        e = YA.SIYAH, YA.KIRMIZI, YA.KIRK; YA.SIYAH, YA.KIRMIZI, YA.KIRK = np.asarray(renk_dis, float), np.asarray(renk_ic, float), np.asarray(biye if biye is not None else renk_ic, float) * .85
        if getattr(s, "_kum", None) is None: print("yaka atlandi: dis giysi yok"); return
        yz = (getattr(s, "v", None), getattr(s, "f", None))
        try: s.yaka_dik(h, gap0, gap1, kal)
        finally: YA.SIYAH, YA.KIRMIZI, YA.KIRK = e; s.v, s.f = yz          # arma / desen yine cübbeye otursun

    def yuzey_ad(s, ad):
        """adı verilen son kumaş parçasının yüzeyi (iç tişöre arma basmak için)"""
        p = [q for q in s.T.parca if q["ad"] == ad][-1]; return np.asarray(p["v"], float), np.asarray(p["f"])

    def onluk_r(s, alt, yari, renk):
        n0 = len(s.T.parca); s.onluk(alt, yari); s.boya_son(n0, renk)

    def sirt_pant_sil(s, alt, ust=None, ilk=.015):
        """uzun üst katın HER YÖNDEN örttüğü pantolon / içlik yüzleri silinir (oyun duruşunda içinden taşıyordu): gövde ekseninden
        köşeye giden ışın dışarıda üst kata çarpıyorsa köşe örtülü; önü açık cübbede açıklıktan görünen kısım kalır"""
        o = s.o; y0, y1 = alt + .03 * o, (s.belY + .07 * o) if ust is None else ust; Yc = K.Yuzey(s.v, s.f); cz = s.j["Neck"][2] * .5; sil = 0
        for p in s.T.parca:
            if p["ad"] not in ("pant", "ic", "icbiye", "hakama"): continue
            v = p["v"]; m0 = (v[:, 1] > y0) & (v[:, 1] < y1); ort = np.zeros(len(v), bool); I = np.flatnonzero(m0)
            if len(I):
                d = v[I] - np.c_[np.zeros(len(I)), v[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
                O = v[I] + d * .002; t = Yc.isin(O, d, .12)[0]; ort[I] = np.isfinite(t)
            m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(v), -1); yy[k] = np.arange(len(k))
            for q in ("v", "n", "c", "W"):
                if p.get(q) is not None and len(p[q]) == len(v): p[q] = p[q][k]
            p["f"] = yy[p["f"][m]]
        s.T.parca[:] = [p for p in s.T.parca if len(p["f"])]; print("örtülü alt kat silindi", sil)
