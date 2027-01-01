"""Köylü ve genin dışındaki kıyafetlere yeni ayakkabıyı takar (modelin içine). Tasarım aynı kalır: renk, sargı ve çıplak baldır oyundaki kayıttan.
Kaynak: yeni sargılı hâl (yenile2) varsa o, yoksa kıyafetin kendi dosyası. Paça ile ayakkabı arasında oyunun BOYADIĞI sargı görünüyorsa yerine kısa temiz sargı gelir.
python ayak_bak.py <i> <n> [set,...]  → _tmp/kiyafet_bl/ayakli/<set>_<g>.bin + rapor ayak/bak_<i>.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, kit as K, ham, ayakkabi as AY, ayak_tak as AT, ayak_tur as TR, paca_astar as PA
UST0 = np.array([.165, .205, .37]); TUR = ("shinobi", "sandal"); SK = json.load(open(ham.R + "setler_oyun.json", encoding="utf8")); BOYALI = ("ayak_ust", "ayak_biye", "ayak_topuk", "ayak_dikis", "ayak_yirtmac")


def ortu(V, F, A, sd, y):
    """bacağın çevresinde bu yükseklikte kumaş var mı: dolu açı oranı (yüzey noktalarından)"""
    a, b = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; m = b + (a - b) * (y - b[1]) / (a[1] - b[1]); d = V[np.abs(V[:, 1] - y) < .013] - m; r = np.hypot(d[:, 0], d[:, 2]); d = d[r < .115]; return len(np.unique((np.arctan2(d[:, 0], d[:, 2]) / (2 * np.pi) * 16).astype(int) % 16)) / 16 if len(d) else 0


def noktalar(v, f):
    """üçgenlerin içine de nokta: seyrek örgülü paça boş sanılmasın"""
    t = v[f]; u = [v]; r = np.random.default_rng(0)
    for _ in range(6): w = r.dirichlet((1, 1, 1), len(f)); u.append(np.einsum("ij,ijk->ik", w, t))
    return np.concatenate(u)


def bant_duzelt(o, v, f):
    """havada kalan siyah bilek bandı silinir, rengi sargının en alt turlarına geçer"""
    import ayir; _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv]; o["c"] = c = o["c"].copy(); sil = np.zeros(n, bool)
    for i in range(n):
        m = lt == i
        if v[m, 1].max() < .30 and v[m, 1].min() < .24 and np.median(c[m][:, :3].mean(1)) < .22 and np.ptp(v[m, 1]) > .03: sil[i] = True
    k = (v[:, 1] < .222) & (c[:, :3].mean(1) > .3); c[k, :3] *= .13; print("bant", sil.sum(), "koyu köşe", k.sum()); return f[~sil[lt[f[:, 0]]]]


def ten_bastir(o, v, f):
    """modeldeki baldır teni sargının dışına taşıyorsa sargının altına bastırılır (yalnız ten renkli köşe, yalnız örtülen yerde)"""
    c = o["c"][:, :3].astype(float); ten = (c[:, 0] > c[:, 2] * 1.32) & (c[:, 0] > .62) & (c[:, 1] > c[:, 2] * 1.02) & (v[:, 1] < .62); ft = ten[f].all(1); alt = (v[:, 1] < .60)[f].all(1) & ~ten[f].any(1)
    if ft.sum() < 20 or alt.sum() < 20: return v
    u, F = np.unique(f[alt], return_inverse=True); Yq = K.Yuzey(v[u], F.reshape(-1, 3)); k = np.unique(f[ft]); q, fi, w, D = Yq.yakin(v[k]); n = K.nrm(Yq.al(Yq.n, fi, w)); h = ((v[k] - q) * n).sum(1); yan = np.linalg.norm(v[k] - q - n * h[:, None], axis=1); m = (yan < .004) & (h > -.0045) & (h < .012); v = v.copy(); v[k[m]] -= n[m] * (h[m] + .0045)[:, None]; print("ten bastırılan", m.sum()); return v


ZIRHLI = ("ss_kizil_zirh",); KB = {}
TUR_EL = {"ss_takajo": "koyu_sandalet", "ss_suisho": "koyu_sandalet", "ss_amagappa": "koyu_sandalet", "ss_sumie": "koyu_sandalet", "ss_ishikudaki": "koyu_sandalet", "ss_nisshoku": "koyu_sandalet", "ss_kumogasumi": "koyu_sandalet", "ss_hibiware": "koyu_sandalet", "ss_usurai": "koyu_sandalet", "ss_honebari": "koyu_sandalet", "ss_kokusa": "koyu_sandalet", "ss_karakurishi": "koyu_sandalet", "ss_kodama": "zori", "ss_siyah_ceket": "uzun_shinobi", "ss_buz_kimono2": "shinobi", "set_shakunetsu": "shinobi", "set_taka_kunoichi": "shinobi", "set_kuro_iryo": "shinobi", "ss_fuji_obi": "shinobi", "ss_fuji_zukin": "shinobi", "ss_taka_kosode": "shinobi", "set_yu_osa": "shinobi"}                                                      # kaynağa göre seçilen ayakkabı (oyundaki tür adı değişmeden)
ASIL = ("set_kumo_jonin", "set_sengoku", "ss_sango_haori")                                                             # yenilenmiş sargısı plakaya / tozluğa karışanlar: kendi aslından


def ek_sargi(ad, A, paca, bos):
    """boyalı sargının yerine kısa temiz sargı: ayakkabı ağzından paçaya. Düz bacak duruşunda kurulur → dinlenme duruşunda döner"""
    A.T.parca[:] = []
    for sd, p, b in zip(("Left", "Right"), paca, bos):
        ust = min((p if p is not None else 9) + .012, A.diz - .125 * A.o)
        if b and ust > A.agz + .012: A.sargi(sd, ust)
    if not A.T.parca: return []
    A.T.yaz("eb_" + ad, "ayak"); x = ham.oku("eb_" + ad, "ayak"); [os.remove(ham.R + "ayak/eb_" + ad + u) for u in (".bin", ".parca.json")]; return [dict(v=x["v"], f=x["f"], c=x["c"][:, :3], W=x["W"], n=x["n"])]


def paca_indir(o, v, f, A, ad):
    """paça sargıya yetişmiyorsa (arada bacak boş kalıyordu) FORMÜL: paça bacak ekseni boyunca bileğin üstüne iner, ağzı sargıya toplanır. Kaval plakalı olanda (ZIRHLI) paça değil sargı uzar → dönen değer sargının yeni üstü"""
    import ayir; ss = AT.ss; _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv]; v0 = v; v = v.copy(); W = o["W"] = o["W"].astype(float).copy(); N = noktalar(v0, f[(v0[:, 1] < A.diz + .12)[f].any(1)]); Y_ = np.arange(A.agz + .02, A.diz + .02, .008); sar = [None, None]; is_ = False
    bk = lambda t: sum(W[:, A.bi(t + x)] for x in ("UpperLeg", "LowerLeg", "Foot")); fark = bk("Left") - bk("Right"); sol_ = np.where(np.abs(fark) > .05, fark > 0, v0[:, 0] > 0)      # bacak kemikten: bol paça ortayı aşınca öbür bacağa yapışmasın
    for i, (sd, y_) in enumerate((("Left", 1), ("Right", -1))):
        c = np.array([ortu(N, None, A, sd, y) for y in Y_]) > .72; b = np.flatnonzero(~c)
        if not c[:3].any() or not len(b) or not c[b[0]:].any(): continue
        yw = Y_[b[0] - 1]; yp = Y_[b[0] + np.flatnonzero(c[b[0]:])[0]]
        if yp - yw < .014: continue
        if ad[:-2] in ZIRHLI: sar[i] = yp + .03; continue
        a_, c_ = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; e = lambda t: c_ + (a_ - c_) * ((t - c_[1]) / (a_[1] - c_[1]))[:, None]; yan = sol_ == (y_ > 0); u = v0[yan & (np.abs(v0[:, 1] - yw + .01) < .012)]; dw = (u - e(u[:, 1])) * [1, 0, 1]
        if (np.linalg.norm(dw, axis=1) < .09).sum() < 8: u = N[(N[:, 0] * y_ > 0) & (np.abs(N[:, 1] - yw + .01) < .012)]; dw = (u - e(u[:, 1])) * [1, 0, 1]      # seyrek köşeli sargı: yüzey noktaları
        rw = np.percentile(np.linalg.norm(dw, axis=1)[np.linalg.norm(dw, axis=1) < .09], 80)
        for k in range(n):
            m = (lt == k) & yan
            if m.sum() < 30: continue
            t = v0[m]; y0 = t[:, 1].min()
            if not (yw + .004 < y0 < yp + .05 and t[:, 1].max() > y0 + .06 and AT.paca_mi(t, y0 + .02)): continue
            ust = max(A.diz + .04, y0 + .13); yh = yw - .012; m &= v0[:, 1] < ust; y = v0[m, 1]; q = np.clip((ust - y) / (ust - y0), 0, 1); yn = ust - (ust - y0) * q - (y0 - yh) * (q ** 1.35); d = (v0[m] - e(y)) * [1, 0, 1]; r = np.linalg.norm(d, axis=1) + 1e-9; h = yn < yh + .012; ra = np.percentile(r[h], 75) if h.any() else r.mean(); kis = min(1., (rw + .0125 * A.o) / ra); r2 = r * (1 - (1 - kis) * ss(yh + .075, yh + .006, yn)); r2 = np.where(h, np.maximum(r2, rw + .003), r2)
            v[m] = e(yn) * [1, 0, 1] + d / r[:, None] * r2[:, None] + np.outer(yn, [0, 1, 0]); g = ss(A.diz + .02, A.diz - .07, yn)[:, None]; w = W[m] * (1 - g); w[:, A.bi(sd + "LowerLeg")] += g[:, 0]; W[m] = w; is_ = True
    if is_: q = np.linalg.norm(v - v0, axis=1) > 1e-6; nn = K.normaller(v, f); o["n"] = np.where(q[:, None], np.where(((nn * o["n"]).sum(1) < 0)[:, None], -nn, nn), o["n"])
    return v, sar, is_


def sargi_sok(o, v, f, A, ad, uz):
    """kısa sargının turları çıkar, yerine paçaya kadar çıkan sargı girer (kaval plakasının arkası boş kalmaz)"""
    import ayir; _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv]; sil = np.zeros(n, bool)
    for k in range(n): t = v[lt == k]; sil[k] = len(t) > 20 and t[:, 1].max() < A.agz + .25 and np.ptp(t[:, 1]) < .07 and np.ptp(t[:, 0]) > .05 and np.ptp(t[:, 2]) > .06 and np.hypot(np.abs(t[:, 0]) - .085, t[:, 2] + .04).max() < .09
    A = ayak(ad[-1], np.percentile(o["c"][sil[lt]][:, :3], 88, axis=0)) if sil.any() else A; A.T.parca[:] = []; [A.sargi(sd, u) for sd, u in zip(("Left", "Right"), uz) if u]; A.T.yaz("eb_" + ad, "ayak"); x = ham.oku("eb_" + ad, "ayak"); [os.remove(ham.R + "ayak/eb_" + ad + u) for u in (".bin", ".parca.json")]; A.T.parca[:] = []
    kal = ~sil[lt]; yer = np.cumsum(kal) - 1; F = yer[f[kal[f].all(1)]]; C = o["c"]; c = x["c"][:, :3]; c = np.c_[c, np.ones(len(c))] if C.shape[1] == 4 else c; o = dict(o, v=np.concatenate([v[kal], x["v"]]), n=np.concatenate([o["n"][kal], x["n"]]), c=np.concatenate([C[kal], c]), W=np.concatenate([o["W"][kal], x["W"]])); return o, np.concatenate([F, x["f"] + kal.sum()])


def kalca_bastir(o, v, f, A, ad, pay=.020):
    """eteğin / ceketin altında kalan pantolon arkada 2 cm içeri: koşarken kalça ve bacak kumaşı delip çıkmaz. Yalnız üstü başka kumaşla örtülü köşe; beden o bölgede zaten çizilmiyor"""
    import ayir; _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv]; hip = A.j["LeftUpperLeg"][1]; pan = np.zeros(n, bool); ort_ = np.zeros(n, bool); say = np.bincount(lt, minlength=n)      # ort_: etek / ceket / pelerin (kalçadan aşağı sarkan geniş kumaş); kese, uyluk bandı, kısa yelek değil
    for k in np.flatnonzero(say > 60):
        t = v[lt == k]; y = t[:, 1]
        if y.max() > hip - .10 and y.min() < A.diz + .10 and y.max() < hip + .30 and (np.abs(y - max(y.min() + .03, A.diz)) < .012).sum() > 8 and AT.paca_mi(t, max(y.min() + .03, A.diz)): pan[k] = True
        elif y.max() > hip and y.min() < hip - .14 and np.ptp(y) > .15 and np.ptp(t[:, 0]) > .13: ort_[k] = True
    P = pan[lt]; m = P & (v[:, 1] > A.diz - .02) & (v[:, 1] < hip + .16); g = f[ort_[lt[f[:, 0]]]]; g = g[(v[g][:, :, 1].max(1) > A.diz - .1) & (v[g][:, :, 1].min(1) < hip + .2)]
    if m.sum() < 60 or len(g) < 60: return v, 0
    u, F = np.unique(g, return_inverse=True); Yd = K.Yuzey(v[u], F.reshape(-1, 3)); q = np.flatnonzero(m); d = v[q] * [1, 0, 1]; r = np.linalg.norm(d, axis=1) + 1e-9; d = d / r[:, None]; aci = np.abs(np.degrees(np.arctan2(d[:, 0], d[:, 2]))); t = Yd.isin(v[q] - d * .004, d, .10)[0]; ort = np.isfinite(t); s = np.zeros(inv.max() + 1); kap = np.zeros(inv.max() + 1, bool); kap[inv[q[ort]]] = True; ag = AT.ss(45, 85, aci) * AT.ss(.02, .06, r); np.maximum.at(s, inv[q[ort]], ag[ort])
    E = np.unique(np.sort(np.concatenate([inv[f][:, [0, 1]], inv[f][:, [1, 2]], inv[f][:, [2, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; de = np.bincount(E.ravel(), minlength=len(s)) + 1e-9
    for _ in range(10): s = .5 * s + .5 * (np.bincount(E[:, 0], s[E[:, 1]], len(s)) + np.bincount(E[:, 1], s[E[:, 0]], len(s))) / de; s = np.where(kap, s, s * .6)
    k = s[inv[q]] * pay; v = v.copy(); v[q] -= d * k[:, None] * [.6, 0, 1]; return v, int((k > .008).sum())


def sargi_ustu(v, f, A, uz):
    """paça yeni sargıya değmiyor ya da kıl payı değiyorsa sargının yeni üstü: paçanın 2 cm içi (sargi_sok kurar)"""
    n, lt = parcala(v, f); say = np.bincount(lt, minlength=n); uz = list(uz)
    for i, y_ in enumerate((1, -1)):
        yan = v[:, 0] * y_ > 0; st = [v[(lt == k)][:, 1].max() for k in np.flatnonzero(say == 308) if v[lt == k][:, 0].mean() * y_ > 0]; pa = [v[(lt == k) & yan][:, 1].min() for k in np.flatnonzero((say > 100) & (say != 308)) if ((lt == k) & yan).sum() > 60 and v[(lt == k) & yan][:, 1].max() > A.diz + .1 and AT.paca_mi(v[(lt == k) & yan], v[(lt == k) & yan][:, 1].min() + .02)]
        if len(st) > 2 and pa and uz[i] is None and -.030 < min(pa) - max(st) + .012 < .055 and min(pa) + .022 > max(st) + .004: uz[i] = min(pa) + .022
    if any(uz) and not all(uz): uz = [max(x for x in uz if x)] * 2
    return uz


def konc_icine(v, f, A):
    """pantolon bot konçunun / tozluğun içinde kalır: konç hizasında dışarı taşan pantolon köşesi konçun 7 mm altına iner"""
    n, lt = parcala(v, f); v = v.copy(); say = np.bincount(lt, minlength=n); top = 0
    for sd, y_ in (("Left", 1), ("Right", -1)):
        a, b = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; e = lambda t: b + (a - b) * ((t - b[1]) / (a[1] - b[1]))[:, None]; yan = v[:, 0] * y_ > 0
        for k in np.flatnonzero(say > 60):
            t = v[(lt == k)]
            if t[:, 0].mean() * y_ < .03 or t[:, 1].max() > A.diz + .14 or np.ptp(t[:, 1]) < .15 or not AT.paca_mi(t, t[:, 1].min() + .05): continue
            g = f[lt[f[:, 0]] == k]; u, F = np.unique(g, return_inverse=True); Y = K.Yuzey(v[u], F.reshape(-1, 3)); q = np.flatnonzero(yan & (lt != k) & (v[:, 1] > t[:, 1].min() + .004) & (v[:, 1] < t[:, 1].max() - .004)); q = q[[v[lt == lt[i]][:, 1].max() > A.diz + .2 for i in q]]
            if not len(q): continue
            m = e(v[q, 1]) * [1, 0, 1] + v[q] * [0, 1, 0]; d = v[q] - m; r = np.linalg.norm(d, axis=1) + 1e-9; d /= r[:, None]; h = Y.isin(m, d, .16)[0]; ok = np.isfinite(h) & (r > h - .007) & (r < h + .03); v[q[ok]] = m[ok] + d[ok] * (h[ok] - .007)[:, None]; top += int(ok.sum())
    return v, top


def ic_sil(v, f, A, ust=.17):
    """uzun paltonun arkasında kalan iç gömlek ucu (hiçbir açıdan görünmez) çıkar: kalça bükülünce paltoyu delemez. Yalnız gövdeyi saran, belin altında biten iç kat; pantolon ve dış kat kalır"""
    n, lt = parcala(v, f); hip = A.j["LeftUpperLeg"][1]; q = np.flatnonzero((v[:, 1] > hip - .18) & (v[:, 1] < hip + ust + .04)); d = v[q] * [1, 0, 1]; r = np.linalg.norm(d, axis=1) + 1e-9; d /= r[:, None]; g = f[(v[f][:, :, 1].max(1) > hip - .3) & (v[f][:, :, 1].min(1) < hip + ust + .1)]
    u, F = np.unique(g, return_inverse=True); ort = np.zeros(len(v), bool); ort[q] = np.isfinite(K.Yuzey(v[u], F.reshape(-1, 3)).isin(v[q] + d * .003, d, .12)[0]); aci = np.zeros(len(v)); aci[q] = np.abs(np.degrees(np.arctan2(d[:, 0], d[:, 2]))); say = np.bincount(lt, minlength=n); kal = np.ones(len(f), bool)
    for k in np.flatnonzero(say > 60):
        m = lt == k; y = v[m][:, 1]; b = m & (v[:, 1] > hip - .18) & (v[:, 1] < hip + ust)
        if y.max() < hip + .25 or y.min() < hip - .20 or not b.any() or ort[b & (aci > 80)].mean() < .85: continue
        i = b & ort & (aci > 80); kal &= ~i[f].all(1)
    return f[kal], int((~kal).sum())


KONC = ("ss_maskeli_jonin",)
def parcala(v, f):
    import ayir; _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); return n, l[inv]


def kilif_sok(v, f, c, A, sar):
    """yeni kısa sargının üstünü örten ESKİ düz baldır kılıfı (dizin altında biten, bacağı saran, sargı ya da ten renginde tek parça) çıkar; paça sonra sargıya iner (paca_indir)"""
    n, lt = parcala(v, f); c = c[:, :3].astype(float); say = np.bincount(lt, minlength=n); s = sar / np.linalg.norm(sar); kal = np.ones(len(f), bool); yeni = {}
    for k in np.flatnonzero(say == 308): t = v[lt == k]; yeni.setdefault(t[:, 0].mean() > 0, []).append(t[:, 1].max())
    for k in np.flatnonzero((say >= 60) & (say != 308)):
        m = lt == k; t = v[m]; y = t[:, 1]; yan = t[:, 0].mean() > 0
        if len(yeni.get(yan, [])) < 3 or y.max() > A.diz + .02 or not .15 < y.min() < .25 or np.ptp(y) < .10 or min(np.ptp(t[:, 0]), np.ptp(t[:, 2])) < .06: continue
        r = np.median(c[m], axis=0); ren = (r / (np.linalg.norm(r) + 1e-9) * s).sum() > .985 and np.linalg.norm(r) > .75; ten = r[0] > r[2] * 1.32 and r[0] > .62 and r[1] > r[2] * 1.02
        if (ren or ten) and c[m].std(0).max() < .16: kal[lt[f[:, 0]] == k] = False
    return kal


def bilek_doldur(v, f, c, W, S, SW, A, ayak_y, R):
    """ayakkabının ağzı ile paça arasında kalan 1-2 cm açıklığa, ikisinin de içine giren astar: rengi üstündeki kumaşın kendi alt rengi, ağırlığı altta ayakkabıdan üstte kumaştan (bilek bükülünce açılmaz)"""
    from scipy.spatial import cKDTree
    c = c[:, :3].astype(float); g = f[v[f][:, :, 1].min(1) < A.diz]; O = []; m_ = 24; ac = np.arange(m_) / m_ * 2 * np.pi
    if not len(g): return O
    u, F = np.unique(g, return_inverse=True); N = noktalar(v[u], F.reshape(-1, 3)); Ts = cKDTree(S); kc = np.unique(g); Tk = cKDTree(v[kc])
    for sd in ("Left", "Right"):
        a, b = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; e = lambda t: b + (a - b) * ((np.asarray(t) - b[1]) / (a[1] - b[1]))[..., None]
        def dil(P, ic):
            d = (P - e(P[:, 1])) * [1, 0, 1]; r = np.hypot(d[:, 0], d[:, 2]); m = r < .10; q = np.arctan2(d[m, 0], d[m, 2]); i = np.round(q / (2 * np.pi) * m_).astype(int) % m_; x = np.array([np.percentile(r[m][i == k], ic) if (i == k).sum() > 1 else np.nan for k in range(m_)]); return x, i, P[m]
        rs, si, sp = dil(S[S[:, 1] > A.agz - .03], 5); us = np.nanmedian([sp[si == k, 1].max() for k in range(m_) if (si == k).any()]); P = N[N[:, 1] > A.agz - .06]; _, pi, pp = dil(P, 50)
        if len(pp) < 40: continue
        alt = np.array([pp[pi == k, 1].min() if (pi == k).any() else np.nan for k in range(m_)]); hem = np.nanmedian(alt)
        if np.isnan(alt).sum() > 8 or not -.004 < hem - us + .010 < .070 or hem < ayak_y + .003: continue
        rk, _, _ = dil(P[P[:, 1] < hem + .03], 5); dol = lambda x: np.interp(np.arange(m_), np.flatnonzero(np.isfinite(x)), x[np.isfinite(x)], period=m_); rs, rk = dol(rs) - .0022, dol(rk) - .0022
        yu = np.linspace(us - .026, np.nanmax(alt) + .020, 7); t = np.linspace(0, 1, 7); t = t * t * (3 - 2 * t); V = np.concatenate([e(np.full(m_, y)) * [1, 0, 1] + [0, y, 0] + np.c_[np.sin(ac), 0 * ac, np.cos(ac)] * (np.minimum(rs, rk) if 0 < i < 6 else rs if i == 0 else rk)[:, None] for i, y in enumerate(yu)])
        q = np.array([[i * m_ + k, i * m_ + (k + 1) % m_, (i + 1) * m_ + (k + 1) % m_, (i + 1) * m_ + k] for i in range(6) for k in range(m_)]); F_ = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); n_ = K.normaller(V, F_); dis = V - e(V[:, 1])
        if ((n_ * dis).sum(1)).mean() < 0: F_ = F_[:, ::-1]; n_ = -n_
        w = SW[Ts.query(V)[1]] * (1 - np.repeat(t, m_))[:, None] + W[kc[Tk.query(V)[1]]] * np.repeat(t, m_)[:, None]; w /= w.sum(1, keepdims=True); kb = kc[(v[kc, 1] < hem + .02) & (v[kc, 0] * (1 if sd == "Left" else -1) > 0)]; uq, sy = np.unique(np.round(c[kb], 4), axis=0, return_counts=True)
        O.append(dict(v=V, n=n_, c=np.tile(uq[sy.argmax()], (len(V), 1)), W=w, f=F_))
    R["astar"] = len(O); return O


def ic_bastir(v, f, A, pay):
    """kalça çevresinde dış kumaşın altında kalan iç katların (gömlek ucu, iç şort) arka yarısı içeri alınır: koşarken dış eteği delmesin. Dış kat = o bölgede çoğu köşesinin üstünde başka kumaş olmayan parça"""
    n, lt = parcala(v, f); hip = A.j["LeftUpperLeg"][1]; q = np.flatnonzero((v[:, 1] > hip - .16) & (v[:, 1] < hip + .14) & (np.hypot(v[:, 0], v[:, 2]) < .30)); d = v[q] * [1, 0, 1]; r = np.linalg.norm(d, axis=1) + 1e-9; d /= r[:, None]; g = f[(v[f][:, :, 1].max(1) > hip - .24) & (v[f][:, :, 1].min(1) < hip + .22)]
    if len(q) < 60 or len(g) < 60: return v, 0
    u, F = np.unique(g, return_inverse=True); Y = K.Yuzey(v[u], F.reshape(-1, 3)); ort = np.isfinite(Y.isin(v[q] + d * .003, d, .09)[0]); top = np.bincount(lt[q], minlength=n); dis = np.bincount(lt[q], ort, n) / np.maximum(top, 1) < .5; g2 = g[dis[lt[g[:, 0]]]]
    if len(g2) < 60: return v, 0
    u, F = np.unique(g2, return_inverse=True); Y = K.Yuzey(v[u], F.reshape(-1, 3)); ic = ~dis[lt[q]] & np.isfinite(Y.isin(v[q] - d * .004, d, .12)[0]); aci = np.abs(np.degrees(np.arctan2(d[:, 0], d[:, 2]))); s = np.zeros(len(v)); s[q] = ic * AB_ss(50, 95, aci) * AB_ss(hip + .14, hip + .06, v[q, 1]) * AB_ss(.02, .06, r)
    E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); de = np.bincount(E.ravel(), minlength=len(v)) + 1e-9; ilk = s.copy()
    for _ in range(6): s = .5 * s + .5 * (np.bincount(E[:, 0], s[E[:, 1]], len(v)) + np.bincount(E[:, 1], s[E[:, 0]], len(v))) / de; s[ilk == 0] *= .5
    _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); s = (np.bincount(inv, s) / np.bincount(inv))[inv]; s[dis[lt]] = 0; r_ = np.linalg.norm(v * [1, 0, 1], axis=1)[:, None] + 1e-9; return v - v * [1, 0, 1] / r_ * [.6, 0, 1] * s[:, None] * pay, int((s * pay > .008).sum())


AB_ss = AT.ss; IC_PAY = {"set_kiri_jonin": .034, "set_aogiri": .030}
ETEK_PAY = {"set_kiri_atki": .045, "set_kiri_jonin": .038, "set_aogiri": .036}                      # koşarken eteği delen pantolon: arkada daha çok içeri
_A = {}
def ayak(g, renk):
    k = (g, tuple(np.round(renk, 3))); 
    if k not in _A: _A[k] = AY.Ayak(g, sargi=renk)
    A = _A[k]; A.T.parca[:] = []; return A


def yap(s, g):
    q = SK[s]; ad = s + "_" + g; kl = "ozson" if os.path.exists(ham.R + "ozson/" + ad + ".bin") else "kanon" if os.path.exists(ham.R + "kanon/" + ad + ".bin") else "yenile2" if s not in ASIL and os.path.exists(ham.R + "yenile2/" + ad + ".bin") else AT.kaynak(ad)
    if not os.path.exists(ham.R + kl + "/" + ad + ".bin"): return dict(yok=1)
    o = ham.oku(ad, kl); v, f = o["v"].astype(float), o["f"]
    if s == "ss_yelpaze_genc2": f = bant_duzelt(o, v, f)
    if kl == "yenile2" or (kl == "kanon" and os.path.exists(ham.R + "yenile2/" + ad + ".bin")): f = f[PA.sok(v, f, o["c"], K.hexc(q["wraps"]), ayak(g, K.hexc(q["wraps"])).diz)[0]]; f = f[kilif_sok(v, f, o["c"], ayak(g, K.hexc(q["wraps"])), K.hexc(q["wraps"]))]; ku, F2 = np.unique(f, return_inverse=True); f = F2.reshape(-1, 3); v = v[ku]; o.update({x: o[x][ku] for x in "vncW"}); v = ten_bastir(o, v, f)      # paçanın içinde kalan eski sargı atılır
    A = ayak(g, K.hexc(q["wraps"])); v, uz, inen = paca_indir(o, v, f, A, ad)
    if ad == "ss_kum_cocuk_m":                                                                       # sargı koyu baldırın altında kalır, delmez
        n_, l_ = parcala(v, f); m = (np.bincount(l_, minlength=n_)[l_] == 308) & (v[:, 1] > .225); v = v.copy()
        for sd, y_ in (("Left", 1), ("Right", -1)): a_, b_ = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; i = m & (v[:, 0] * y_ > 0); e = (b_ + (a_ - b_) * ((v[i, 1] - b_[1]) / (a_[1] - b_[1]))[:, None]) * [1, 0, 1] + v[i] * [0, 1, 0]; v[i] = e + (v[i] - e) * .86
    if s in KONC: v, KB[ad + "_konc"] = konc_icine(v, f, A)
    if kl == "yenile2" and s != "ss_yelpaze_genc2" and ad != "ss_kum_cocuk_m" and s not in ZIRHLI: uz = sargi_ustu(v, f, A, uz)
    if kl != "ozson": v, kb = kalca_bastir(o, v, f, A, ad, ETEK_PAY.get(s, .020)); KB[ad] = kb
    if s in IC_PAY: v, kb = ic_bastir(v, f, A, IC_PAY[s]); KB[ad + "_ic"] = kb
    if s == "set_aogiri": f, KB[ad + "_sil"] = ic_sil(v, f, A)
    if any(uz):                                                                                      # plakanın arkasındaki sargı paçaya kadar çıkar, kısa sargının yerine geçer
        o, f = sargi_sok(o, v, f, A, ad, uz); v = o["v"].astype(float)
    alt = v[:, 1] < A.diz + .02; m = alt[f].any(1); N = noktalar(v, f[m]) if m.any() else np.zeros((1, 3)); Y_ = np.arange(A.agz - .004, A.diz - .02, .012); R = dict(kaynak=kl); paca = []; tur = TUR_EL.get(s, q["ayak"])
    for sd in ("Left", "Right"): c = np.array([ortu(N, None, A, sd, y) for y in Y_]) > .72; i = np.flatnonzero(c[:-2] & c[1:-1] & c[2:]); paca.append(float(Y_[i[0]]) if len(i) else None)
    R["paca"] = paca; ek = []; bos = [p is None or p > A.agz - .006 for p in paca]; ciplak = any(bos) and int(q["desen"] or 0) in (11, 13)      # çıplak bilek: beden ayakkabının içine kadar çizilir
    if tur in TUR and any(bos) and int(q["desen"] or 0) not in (11, 13) and kl == AT.kaynak(ad):
        ek = ek_sargi(ad, A, paca, bos); R["ek_sargi"] = len(ek)
    eski_y = float(ham.oku(ad, "ham")["meta"].get("foot_y", -9)) if os.path.exists(ham.R + "ham/" + ad + ".bin") else -9.0; eski_y = max(eski_y, A.ay + .075)
    if tur not in TUR:                                                                               # çizme, tabi, zōri...: kendi türünde
        B_ = TR.kur(tur, g, int(q["desen"] or 0), K.hexc(q["sandal"]), K.hexc(q["wraps"]), paca); x = "et_" + ad; B_.T.yaz(x, "ayak"); y = ham.oku(x, "ayak"); [os.remove(ham.R + "ayak/" + x + u) for u in (".bin", ".parca.json")]; ust = max(B_.konc.values()) if B_.konc else 0
        bos = [p is None or p > ust - .004 for p in paca] if ust else [True, True]; R["tur"] = tur; 
        if any(bos) and int(q["desen"] or 0) not in (11, 12, 13) and tur not in ("terlik", "sargili_bot") and (kl == AT.kaynak(ad) or not ust): e = A.agz; A.agz = ust + .004 if ust else e; ek = ek_sargi(ad, A, paca, bos); A.agz = e; R["ek_sargi"] = len(ek)
        L = [dict(v=v, n=o["n"], c=o["c"], W=o["W"], f=f)] + ek + [dict(v=y["v"], n=y["n"], c=y["c"][:, :3], W=y["W"], f=y["f"])]; return son(ad, L, eski_y if any(bos) else -.5, R)                      # paça konçun içindeyse bedenin ayağı hiç çizilmez
    y = ham.oku("yalin_" + g, "ayak"); cy = y["c"][:, :3].astype(float).copy(); j = 0; r = K.hexc(q["sandal"]); r = np.maximum(r, .085)
    for a, k in json.load(open(ham.R + "ayak/yalin_" + g + ".parca.json", encoding="utf8")):
        if a in BOYALI: cy[j:j + k] = np.clip(cy[j:j + k] / UST0 * r, 0, 1)
        j += k
    ay_ = eski_y if ciplak or any(p is None or p > A.diz - .14 * A.o for p in paca) else A.agz - .022 * A.o; V_ = np.concatenate([v] + [x["v"] for x in ek]); C_ = np.concatenate([o["c"][:, :3]] + [x["c"][:, :3] for x in ek]); W_ = np.concatenate([o["W"]] + [x["W"] for x in ek]); F_ = np.concatenate([f] + ([ek[0]["f"] + len(v)] if ek else []))
    ek += bilek_doldur(V_, F_, C_, W_, y["v"].astype(float), y["W"].astype(float), A, ay_, R); L = [dict(v=v, n=o["n"], c=o["c"], W=o["W"], f=f)] + ek + [dict(v=y["v"], n=y["n"], c=cy, W=y["W"], f=y["f"])]; return son(ad, L, ay_, R)


def son(ad, L, ayak_y, R):
    n = np.cumsum([0] + [len(x["v"]) for x in L]); C = [np.c_[x["c"][:, :3], np.full(len(x["v"]), .88)] if i else (x["c"] if x["c"].shape[1] == 4 else np.c_[x["c"], np.ones(len(x["v"]))]) for i, x in enumerate(L)]
    ham.yaz(ad, *(np.concatenate([np.asarray(x[k], float) for x in L]) for k in "vn"), np.concatenate(C), np.concatenate([x["W"] for x in L]), np.concatenate([x["f"] + k for x, k in zip(L, n)]), klasor="ayakli"); p = ham.R + "ayakli/" + ad + ".bin"; d = open(p, "rb").read(); k = d.index(b"\n"); B = json.loads(d[:k]); B["ayak_y"] = float(ayak_y); B.update(tam=1) if R.get("kaynak") == "ozson" else None; R["ayak_y"] = float(ayak_y); open(p, "wb").write(json.dumps(B).encode() + d[k:]); R["ucgen"] = int(sum(len(x["f"]) for x in L)); return R


if __name__ == "__main__":
    i, n = int(sys.argv[1]), int(sys.argv[2]); sec = sys.argv[3].split(",") if len(sys.argv) > 3 else [s for s, q in SK.items() if q["ayak"] != "yalin" and not s.startswith(("set_v_", "genin_"))]; os.makedirs(ham.R + "ayakli", exist_ok=True); O = {}
    for s in sorted(sec)[i::n]:
        for g in "mf":
            try: O[s + "_" + g] = yap(s, g)
            except Exception as e: O[s + "_" + g] = {"hata": repr(e)[:200], "iz": __import__("traceback").format_exc()[-700:]}
    json.dump(KB, open(ham.R + "ayak/kalca_%d.json" % i, "w")); json.dump(O, open(ham.R + "ayak/bak_%d.json" % i, "w"), default=float); print("BAK", len(O), "hata", [k for k, x in O.items() if "hata" in x], "yok", sum("yok" in x for x in O.values()), "ek sargı", sum("ek_sargi" in x for x in O.values()))
