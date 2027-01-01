"""YENI SEHIR MOTORU: plan/sehir_ortak.py + plan/arazi.py ustunde; fark: (1) taban = GUNCEL dunya yuksekligi, kenar farki 0, (2) irmak su yuzu kaynaktan asagi tek yonlu iner,
(3) 'ek' listesi: kesin yukseklikli parcalar (istinat duvari, simge, tarla), (4) butun cikti _tmp/sehir_yeni/cikti/ altinda; godot/ altina HICBIR SEY yazmaz."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from koy_ortak import *   # Sehir, Arazi, egri, ss, cali, kazik, lambalar...
from dunya_taban import taban
import contourpy
CIK = KOK + '_tmp/sehir_yeni/cikti/'; KAT = {v['ad']: v for v in json.load(open(KOK + '_tmp/sehir_yeni/katalog.json')).values() if v['dizin'] not in ('uzak', 'lod')}; KAT.update(json.load(open(KOK + '_tmp/sehir_yeni/yeni_model.json')))


class Yer(Arazi):
    def __init__(s, S, ad):
        super().__init__(S); _, _, B, s.v = taban(ad); s.B = B; s.c = float(B[450, 450]); s.B0 = B - s.c; s.irm = []; s.R0, s.R1 = 790., 885.

    def kenar(s):   # H goreli; disarida dunya zeminine doner
        m = 1 - ss(s.R0, s.R1, s.D); s.H = s.H * m + s.B0 * (1 - m)

    def vadi(s, P, hw, r, pay=1.1, egim=.07, son=None):   # yollardan ONCE: irmagin genis vadisi (yol sonradan yumusak iner)
        P = egri(P, 6.); d, k = s.uzak(P); su = np.minimum.accumulate(s.al(s.H, *P.T) - pay); su = su if son is None else np.maximum(su, son); hed = np.interp(k, np.arange(len(P)), su) + pay + egim * np.maximum(d - hw - 6, 0); q = ss(r, r * .45, d); s.H = np.where(s.H > hed, s.H * (1 - q) + hed * q, s.H)

    def yol_yumusat(s, tur=3):   # kavsaklarda iki yolun kot farki: yalniz yol seridi ve omuzu boyunca yumusatma
        w = (s.YM > -2.5).astype(float); k = ss(-6., -1., s.YM)
        for _ in range(tur): H = nd.gaussian_filter(s.H * w, 3.) / np.maximum(nd.gaussian_filter(w, 3.), 1e-3); s.H = s.H * (1 - k) + H * k

    def irmak(s, P, hw, derin=1.6, pay=.5, kiyi=5., bas=None, son=None, vadi=0., ad='irmak'):
        """su yuzu = kiyidaki en alcak zemin - pay, kaynaktan asagi yalniz iner; yatak kazilir; yol gecisi kopru olur"""
        P = egri(P, 6.); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-6); N = np.stack([-T[:, 1], T[:, 0]], 1); kot = np.min([s.al(s.H, *(P + N * k).T) for k in (-hw - 2, -hw * .5, 0, hw * .5, hw + 2)], 0) - pay
        if bas is not None: kot[0] = min(kot[0], bas)
        if son is not None: kot = np.maximum(kot, son)
        su = np.minimum.accumulate(kot)
        if son is not None: su[-1] = son; su = np.maximum(su, son)
        d = np.full(s.X.shape, 1e9); yz = np.zeros(s.X.shape)   # en yakin noktanin su kotu
        for i, (a, b) in enumerate(zip(P, P[1:])):
            ab = b - a; t = np.clip(((s.X - a[0]) * ab[0] + (s.Z - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1); q = np.hypot(s.X - a[0] - ab[0] * t, s.Z - a[1] - ab[1] * t); y = q < d; d = np.where(y, q, d); yz = np.where(y, su[i] + (su[i + 1] - su[i]) * t, yz)
        if vadi: k = ss(vadi, hw + kiyi, d); hed = yz + pay + .05 * np.maximum(d - hw - kiyi, 0); s.H = np.where(s.H > hed, s.H * (1 - k) + hed * k, s.H)
        # kiyi: su kenarinin hemen disi en az su + .25 (tasma yok); yatak icbukey
        k2 = (d < hw + kiyi + 4) & (d >= hw + .5); s.H = np.where(k2, np.maximum(s.H, yz + .3), s.H); ic = ss(hw + 1.2, hw * .35, d); s.H = np.where(d < hw + 1.2, np.minimum(s.H, yz + .3) * (1 - ic) + (yz - derin) * ic, s.H); s.SU |= d < hw + 1.; gec = []
        for p, w_, hs in s.OM:
            cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; ic = s.al(d, *p.T) < hw + 2.2; i = 0
            while i < len(p):
                if not ic[i]: i += 1; continue
                j = i
                while j + 1 < len(p) and ic[j + 1]: j += 1
                a, b = max(i - 1, 0), min(j + 1, len(p) - 1); gec.append([*map(lambda v: round(float(v), 2), (p[a][0], p[a][1], max(s.al(s.H, [p[a][0]], [p[a][1]])[0], 0 * hs[a] - 99) + .08, p[b][0], p[b][1], s.al(s.H, [p[b][0]], [p[b][1]])[0] + .08)), w_]); i = j + 1
        s.irm.append(dict(ad=ad, P=P, su=su, hw=hw, gec=gec)); return gec

    def havuz(s, x, z, a, b, su, derin=1.8, kiyi=6., ad='gol', bahce=1.):   # elips golet: kiyi su + .35'e oturur
        e = (np.hypot((s.X - x) / a, (s.Z - z) / b) - 1) * min(a, b); k = ss(kiyi, 0, e); hed = np.maximum(s.H, su + .35); hed = hed * (1 - k) + (su + .35) * k; s.H = np.where(e < kiyi, hed, s.H); i = ss(0, -min(a, b) * .4, e); s.H = np.where(e < 0, (su + .35) * (1 - ss(0, -1.5, e)) + (su - .35) * ss(0, -1.5, e) - i * (derin - .35), s.H)
        s.SU |= e < -.5; s.gol.append([x, z, round(su, 2), round(a + 3, 1), round(b + 3, 1)])


def hat(A, F, seviye):   # F alaninin es yukselti cizgileri (dunya koordinati)
    return [np.asarray(q) for q in contourpy.contour_generator(A.X[0], A.Z[:, 0], F).lines(seviye)]


def kisa_sokak(S, n0, enaz=46.):   # adalarin birkac metrelik cikmazlari kalkar, sokak alani yeniden cizilir
    S.YOL = S.YOL[:n0] + [q for q in S.YOL[n0:] if np.hypot(*np.diff(np.asarray(q[0]), axis=0).T).sum() >= enaz]; S.MES[:] = -6.; M = dict(S.MEY)
    for p, hw, t in S.YOL: S.ciz(np.asarray(p, float), hw)
    for a, q in M.items(): S.meydan(a, *q)
    S.SOK = S.MES > -.15


def carpisan(S, kural=.35):   # yan yana evlerin sacak temasi: kucuk olan kalkar
    from denetim import sat
    P = lambda q: kose(q[1], q[2], q[3], *(lambda f: (f[0], f[1], -f[2], f[3]))(S.FP[q[0]])); sb = [P(q) for q in S.ODA.values()]; al = lambda q: (S.FP[q[0]][1] - S.FP[q[0]][0]) * (S.FP[q[0]][2] + S.FP[q[0]][3]); o = []
    for q in sorted(S.YAPI, key=al, reverse=True):
        p = P(q)
        if all(math.hypot(b[0][0] - p[0][0], b[0][1] - p[0][1]) > 60 or sat(p, b) <= kural for b in sb): sb.append(p); o.append(q)
    print('carpisan ev -%d' % (len(S.YAPI) - len(o))); S.YAPI = o


def kiyi(S, A, KAY, aralik=5.5):   # su kenari: kumeli az tas, sig yerde kamis, geride egrelti ve cali; bosluklu, kesintisiz bant degil
    R = S.R; G = A.gur(38, 77); n = [0] * 4
    for q in A.irm + [dict(P=np.array([(g[0] + (g[3] - 3) * math.sin(t), g[1] + (g[4] - 3) * math.cos(t)) for t in np.arange(0, 6.3, 6 / max(g[3], g[4]))]), hw=0., gol=1) for g in A.gol]:
        T = np.gradient(q['P'], axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-6)
        for i in range(0, len(q['P'])):
            for s in (-1, 1):
                if 'gol' in q and s < 0: continue
                nn = np.array([-T[i][1], T[i][0]]) * s * (-1 if 'gol' in q else 1); g = float(A.al(G, *q['P'][i][:, None])[0]); dar = q['hw'] < 4 and 'gol' not in q
                def yer(u): p = q['P'][i] + nn * (q['hw'] + u) + T[i] * R.uniform(-2.5, 2.5); return p if S.mes(*p) < -2.5 and A.al(A.YM, *p[:, None])[0] < -2.5 and abs(p).max() < 850 else None
                if g > .18 and R.random() < (.3 if dar else .5) and (p := yer(R.uniform(.4, 2.))) is not None: kazik(A, KAY, R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), *p, R.uniform(0, 6.28), R.uniform(.35, .6) if dar else R.uniform(.7, 1.5)); n[0] += 1
                if g < -.1 and R.random() < (.12 if dar else .45) and (p := yer(R.uniform(-.3, .8))) is not None: S.AGAC.append([R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_water_swamp_reeds')), round(float(p[0]), 1), round(float(p[1]), 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.7, 1.1), 2)]); n[1] += 1
                if R.random() < .4 and (p := yer(R.uniform(2., 6.))) is not None: S.AGAC.append([R.choice(('gc_fern_a', 'gc_fern_b', 'gc_water_wet_fern', 'gc_moss_mound_b', 'gc_flowers_wild_b')), round(float(p[0]), 1), round(float(p[1]), 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.8, 1.3), 2)]); n[2] += 1
                if R.random() < .1 and (p := yer(R.uniform(4., 9.))) is not None: S.AGAC.append([R.choice(CAL), round(float(p[0]), 1), round(float(p[1]), 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.7, 1.2), 2)]); n[3] += 1
    print('kiyi tas/kamis/egrelti/cali', n)


def dizi(p, adim):   # polyline'i esit adimla ornekler: nokta, birim teget
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; o = []
    for u in np.arange(0, c[-1] - adim, adim): a = np.array([np.interp(u, c, p[:, k]) for k in (0, 1)]); b = np.array([np.interp(u + adim, c, p[:, k]) for k in (0, 1)]); o.append((a, b))
    return o


def istinat(S, A, basamak, patika, kosul=None):
    """basamak: [(alan F, seviye, yukseklik 2|4)]. Duvar yalniz zemin gercekten dik basamaksa (yumusak yamacta yok); patikanin kestigi yere merdivenli parca oturur ve zemini oyulur."""
    from matplotlib.path import Path
    L, M = [], []; K0 = 'terrace_stone_masonry_'
    for F, sv, yk in basamak:
        fh = lambda q: float(A.al(F, [q[0]], [q[1]])[0])
        def dene(o, t, nm, mer=False):
            n = np.array([-t[1], t[0]]); n = -n if fh(o + n * 3) > fh(o - n * 3) else n; alt, ust = A.h(*(o + n * 3.2)), A.h(*(o - n * (4. if not mer else 3.4)))
            if not yk * .72 < ust - alt < yk * 1.35: return None
            if max(S.mes(*(o + t * m + n * k)) for m in (-4, 0, 4) for k in (0, 1.5)) > (-.4 if not mer else 9) or A.al(A.SU.astype(float), *np.stack([o + t * m for m in (-4, 0, 4)]).T).max() > .05 or (kosul and not kosul(*o)): return None
            yaw = math.atan2(n[0], n[1]); ax = np.array([math.cos(yaw), -math.sin(yaw)]); on = o + n * 1.7; q = on - ax * 4.; return [nm, round(float(q[0]), 2), round(ust - yk + .03, 2), round(float(q[1]), 2), round(yaw, 4), 1., 1., 1.], n, on, ax
        for p in hat(A, F, sv):
            c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            if c[-1] < 20: continue
            at = lambda u: np.array([np.interp(u, c, p[:, 0]), np.interp(u, c, p[:, 1])]); mr = []
            for pt in patika:
                d = np.array([np.hypot(*(pt - at(u)).T).min() for u in np.arange(0, c[-1], 1.)]); u = float(d.argmin())
                if d.min() < 1.6 and 6 < u < c[-1] - 6 and all(abs(u - w) > 12 for w in mr):
                    t = at(u + 4) - at(u - 4); t /= np.hypot(*t); r = dene(at(u), t, K0 + 'slot_%d' % yk, True)
                    if r is None: continue
                    e, n, on, ax = r; L.append(e); M.append((*at(u), yk)); mr.append(u); b_ = -((A.X - on[0]) * n[0] + (A.Z - on[1]) * n[1]); a_ = (A.X - on[0]) * ax[0] + (A.Z - on[1]) * ax[1]; der = 9.5 if yk == 4 else 4.2
                    g = (np.abs(a_) < 2.3) & (b_ > -1.) & (b_ < der + 1.5); A.H = np.where(g, np.minimum(A.H, e[2] + yk * np.clip(b_ / der, 0, 1) - .3), A.H)
            uc = sorted(mr); sin = [0.] + uc + [c[-1]]
            for i, (u0, u1) in enumerate(zip(sin, sin[1:])):   # duvarlar merdivenden disa dogru dizilir
                son = i > 0 or not uc; u = u0 + (4.1 + 4.0 if i > 0 else 4.); yon = 1
                if i == 0 and uc: u, yon = u1 - 8.1, -1
                while (u < u1 - (8. if i < len(sin) - 2 else 4.)) if yon > 0 else (u > 4.):
                    t = at(u + 4) - at(u - 4); g = np.hypot(*t)
                    if g > 6.6 and (r := dene((at(u + 4) + at(u - 4)) / 2, t / g, K0 + 'straight_%d' % yk)): L.append(r[0])
                    u += 7.95 * yon
    return L, M


def caglayan(A, q, nm, esik, sx=None, sz=None):
    """irmaktaki her dususe hazir selale modeli (arkasi kaya, tutamli su, kopuk, havuz) oturtur; su seridi dususte kesilir: yukari kol dudakta biter, asagi kol havuzda baslar."""
    kx = dict(yn_selale_m=(30.3, .5, 5.6, 11., 26.), yn_selale_s=(8.3, .3, 1.7, 3.2, 9.))[nm]; P, su = q['P'], q['su'].copy(); D = su[:-1] - su[1:]; EK, F, kol = [], [], []; i = bas = 0
    while i < len(D):
        if D[i] < .22: i += 1; continue
        j = i
        while j < len(D) and D[j] >= .10: j += 1
        dus = su[i] - su[j]
        if dus < esik: i = j + 1; continue
        m = i + int(np.argmax(D[i:j])); t = P[min(m + 2, len(P) - 1)] - P[max(m - 1, 0)]; t = t / np.hypot(*t); ust, alt = su[i], su[j]; sy = dus / kx[0]; X_ = sx or sy; Z_ = sz or sy; lip = P[m] + t * .3; su[i:m + 1] = ust; su[m + 1:j + 1] = alt
        y0 = alt + kx[1] * sy; EK.append([nm, round(float(lip[0]), 2), round(float(y0), 2), round(float(lip[1]), 2), round(math.atan2(t[0], t[1]), 4), round(X_, 3), round(sy, 3), round(Z_, 3)])
        b = (A.X - lip[0]) * t[0] + (A.Z - lip[1]) * t[1]; a = (A.X - lip[0]) * -t[1] + (A.Z - lip[1]) * t[0]; hz = np.hypot(a / (kx[3] * X_ + 1), (b - kx[3] * .5 * Z_) / (kx[3] * .75 * Z_ + 1.5)); A.H = np.where((b > .2) & (hz < 1.), np.minimum(A.H, alt - 1.3 * min(1.6, max(.8, sy * 2))), A.H)   # dalis havuzu
        g = ss(kx[4] * X_ + 6, kx[4] * X_ * .8, np.abs(a)) * ss(-.5, 1.5, b) * ss(kx[4] * Z_ + 8, kx[4] * Z_ * .7, b) * (hz >= 1.) * (nd.distance_transform_edt(~A.SU) * 2 > 1.5); A.H = A.H * (1 - g) + (alt + .35) * g
        ark = (b <= .2) & (b > -kx[4] * .5 * Z_ - 3) & (np.abs(a) > kx[2] * X_ + 1) & (np.abs(a) < kx[4] * X_ * .7); A.H = np.where(ark, np.clip(A.H, ust + .1, ust + 3.), A.H)   # dudagin iki yani ve arkasi kapali
        kol.append((np.vstack([P[bas:m + 1], lip]), np.r_[su[bas:m + 1], ust])); hv = lip + t * (1.2 * Z_ + .4); P = P.copy(); P[m + 1:j + 2] = [hv + (P[min(j + 2, len(P) - 1)] - hv) * k for k in np.linspace(0, .9, len(P[m + 1:j + 2]))]; bas = m + 1; F.append([round(float(lip[0]), 1), round(float(lip[1]), 1), round(float(ust), 2), round(float(alt), 2), round(float(t[0]), 3), round(float(t[1]), 3), nm]); i = j + 1
    kol.append((P[bas:], su[bas:])); return EK, F, [dict(q, P=a, su=b) for a, b in kol if len(a) > 1]


def cephe(S, A, TUR, tohum=3):
    """sokak kenari: evlerin arasindaki bosluklari bahce citi / caliyla kapatir (sokagin kenari belli olur), kapi yanlarina o evin isine uygun esya koyar. Egri zemine koymaz (oyun da koymaz)."""
    R = random.Random(tohum); B = [np.array(kose(q[1], q[2], q[3], S.FP[q[0]][0], S.FP[q[0]][1], -S.FP[q[0]][2], S.FP[q[0]][3])) for q in S.YAPI + list(S.ODA.values()) + S.SAB if q[0] in S.FP]
    M = np.zeros((S.W, S.W), bool); from matplotlib.path import Path
    for q in B: a, b = np.floor(q.min(0)).astype(int) - S.M0, np.ceil(q.max(0)).astype(int) - S.M0 + 1; k = (slice(max(a[1], 0), b[1]), slice(max(a[0], 0), b[0])); M[k] |= Path(q).contains_points(np.c_[S.X[k].ravel(), S.Z[k].ravel()], radius=.3).reshape(S.X[k].shape)
    KP = [(q[1] + math.sin(q[3]) * (S.FP[q[0]][3] + k), q[2] + math.cos(q[3]) * (S.FP[q[0]][3] + k)) for q in S.YAPI + list(S.ODA.values()) for k in (1., 2.6)]; G = set((int(x // 2), int(z // 2)) for x, z in KP)
    dol = M | S.DOLU; ix = lambda p: (int(round(p[1])) - S.M0, int(round(p[0])) - S.M0); ici = lambda p: 0 <= ix(p)[0] < S.W and 0 <= ix(p)[1] < S.W
    def uygun(nm, p, yaw, yolpay=-.35):
        k = KAT[nm]['kutu']; q = kose(p[0], p[1], yaw, k[0], k[1], k[4], k[5]); N = [np.array(q[i]) * (1 - t) + np.array(q[(i + 1) % 4]) * t for i in range(4) for t in (0, .5)] + [np.array(p)]
        if any(not ici(w) or dol[ix(w)] or S.mes(*w) > yolpay or (int(w[0] // 2), int(w[1] // 2)) in G for w in N): return False
        h = A.al(A.H, *np.array(N).T); return np.ptp(h) < .5 and np.abs(h - A.h(*p)).max() < .34 and A.al(A.SU.astype(float), *np.array(N).T).max() < .05
    def koy(nm, p, yaw):
        k = KAT[nm]['kutu']; S.ESY.append([nm, round(float(p[0]), 2), round(float(p[1]), 2), round(yaw, 3)]); q = np.array(kose(p[0], p[1], yaw, k[0], k[1], k[4], k[5])); a, b = np.floor(q.min(0)).astype(int) - S.M0, np.ceil(q.max(0)).astype(int) - S.M0 + 1; kk = (slice(max(a[1], 0), b[1]), slice(max(a[0], 0), b[0])); dol[kk] |= Path(q).contains_points(np.c_[S.X[kk].ravel(), S.Z[kk].ravel()], radius=.4).reshape(S.X[kk].shape)
    n = [0, 0]
    for q in S.YAPI + list(S.ODA.values()):   # kapi yani
        T = TUR[S.mah(q[1], q[2])]['kapi']; f = S.FP[q[0]]; ax = np.array([math.cos(q[3]), -math.sin(q[3])]); on = np.array([math.sin(q[3]), math.cos(q[3])]); o = np.array(q[1:3]); yn = [1, -1]; R.shuffle(yn)
        for y in yn:
            if R.random() > TUR[S.mah(q[1], q[2])]['oran']: continue
            for nm in R.sample(T, min(3, len(T))):
                k = KAT[nm]['kutu']
                p = o + ax * (f[1] - (k[1] - k[0]) / 2 - .2 if y > 0 else f[0] + (k[1] - k[0]) / 2 + .2) + on * (f[3] + .25 - k[4])
                if uygun(nm, p, q[3], .7): koy(nm, p, q[3]); n[0] += 1; break
    for P, hw, t in S.YOL:   # bosluklar
        if hw < 1.8: continue
        P = np.asarray(P, float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        for s in (-1, 1):
            u = 3.; tut = None
            while u < c[-1] - 4:
                o = np.array([np.interp(u, c, P[:, k]) for k in (0, 1)]); d = np.array([np.interp(u + 1, c, P[:, k]) for k in (0, 1)]) - o; d /= max(np.hypot(*d), 1e-6); m = np.array([-d[1], d[0]]) * s; ic = o + m * (hw + 8)
                if not ici(ic) or not S.ALAN[ix(ic)]: u += 4; continue
                mh = S.mah(*o); L = TUR[mh]['cit']
                if tut is None or R.random() < .25: tut = R.choice(L)
                if tut and uygun(tut, o + m * (hw + .75), math.atan2(-m[0], -m[1])): k = KAT[tut]['kutu']; koy(tut, o + m * (hw + .75), math.atan2(-m[0], -m[1])); n[1] += 1; u += k[1] - k[0] + .1
                else: u += 1.5
    print('kapi esyasi', n[0], 'cit', n[1])


def yaz(S, A, ad, kage, gecit, yer, kaya, ek, gm, notlar, atmos=None):
    O = (A.H + A.c).astype('<f4'); O.tofile(CIK + ad + '_arazi.bin'); json.dump(dict(n=A.N, res=A.rs, fade=8.), open(CIK + ad + '_arazi.json', 'w'))
    from PIL import Image
    d = nd.distance_transform_edt(~A.SU) * A.rs; gz, gx = np.gradient(A.H, A.rs); dik = nd.gaussian_filter(nd.maximum_filter(np.hypot(gx, gz), 3), 1.); Image.fromarray((np.clip(1 - d / 7., 0, 1) ** 1.3 * (1 - ss(.7, 1.3, dik)) * 255).astype(np.uint8)).save(CIK + ad + '_kiyi.png')
    dere = [[[round(float(p[0]), 1), round(float(p[1]), 1), round(float(h), 2), round(q['hw'] + .8, 2)] for p, h in zip(q['P'], q['su'])] for q in A.irm]
    J = dict(yapi=S.YAPI, oda=S.ODA, kopru=[], esya=S.ESY, agac=S.AGAC, yol=[[np.round(p, 1).tolist(), round(hw, 2), t] for p, hw, t in S.YOL], meydan=[[a, *map(float, q)] for a, q in S.MEY.items()], koru=S.KOR, kaya=kaya, dam=[], kage=kage, gecit=[g[:6] + [gm] + g[6:] for g in gecit], yer=yer, taban=round(A.c, 3), dere=dere, gol=A.gol, ek=ek, notlar=notlar, sokak_esya=1)
    json.dump(J, open(CIK + ad + '.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False, default=float)
    f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]
    json.dump(dict(cadde={}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 10), z + b * k * math.cos(i * pi / 10)) for i in range(21)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 30 else (.25, .5, .78))]), open(CIK + ad + '_yol.json', 'w'), separators=(',', ':'))
    json.dump(dict(FP={k: v for k, v in S.FP.items() if k in {q[0] for q in S.YAPI} | {q[0] for q in S.ODA.values()} | {kage[0]} | {q[0] for q in S.ESY if q[0] in S.FP}}, YUK={k: KAT[k]['kutu'][3] for k in S.FP if k in KAT}, DAM={}), open(CIK + ad + '_olcu.json', 'w'))
    return J


def cizim(S, A, ad, J, olc=2.):   # plan paftasi: arazi golgeli, su, yol, bina, oda etiketi
    from PIL import Image, ImageDraw, ImageFont
    gz, gx = np.gradient(A.H, A.rs); s = np.clip(.78 + (gx + gz) * .9, .35, 1.15); h = np.clip(A.H / 80, 0, 1)[..., None]; c = (np.array([150, 172, 112]) * (1 - h) + np.array([196, 190, 160]) * h) * s[..., None]; c[A.SU] = (74, 138, 176)
    im = Image.fromarray(np.clip(c, 0, 255).astype('u1')).resize((1800, 1800), 1); d = ImageDraw.Draw(im); T = lambda x, z: (x + 900, z + 900)
    for sv in range(2, 90, 5):
        for p in hat(A, A.H, sv + .01): len(p) > 12 and d.line([T(*q) for q in p[::3]], fill=(120, 128, 92))
    for x, z, a, b in S.MEY.values(): d.ellipse([*T(x - a, z - b), *T(x + a, z + b)], fill=(222, 206, 168))
    for P, hw, t in S.YOL: d.line([T(*q) for q in P], fill=(222, 206, 168), width=int(hw * 2), joint='curve')
    for g in J['gecit']: d.line([T(g[0], g[1]), T(g[3], g[4])], fill=(150, 50, 30), width=int(g[7] * 2) if len(g) > 7 else 6)
    for e in J['ek']:
        k = KAT[e[0]]['kutu'] if e[0] in KAT else [-7, 7, 0, 36, -7, 7]; d.polygon([T(*q) for q in kose(e[1], e[3], e[4], k[0] * e[5], k[1] * e[5], k[4] * e[7], k[5] * e[7])], fill=(110, 104, 96) if 'terrace' in e[0] else (200, 180, 70))
    for e in J['agac']: (not e[0].startswith('gc_')) and d.ellipse([*T(e[1] - 3, e[2] - 3), *T(e[1] + 3, e[2] + 3)], fill=(64, 108, 58))
    for e in J['kaya']: d.ellipse([*T(e[1] - 4, e[2] - 4), *T(e[1] + 4, e[2] + 4)], fill=(120, 116, 108))
    f = ImageFont.truetype('arial.ttf', 15); O = list(S.ODA.items()) + [('lider', J['kage'])]
    for q in S.YAPI + S.SAB: k = S.FP.get(q[0]) or q[4]; d.polygon([T(*w) for w in kose(q[1], q[2], q[3], k[0], k[1], -k[2], k[3])], fill=(176, 112, 84), outline=(70, 40, 30))
    for n, q in O: k = S.FP[q[0]]; d.polygon([T(*w) for w in kose(q[1], q[2], q[3], k[0], k[1], -k[2], k[3])], fill=(226, 66, 46), outline=(60, 20, 10))
    for e in S.ESY: d.point(T(e[1], e[2]), fill=(150, 0, 90))
    for n, q in O + [(k, (0, *v)) for k, v in J['yer'].items()]: x, z = T(q[1], q[2]); d.text((x + 8, z - 8), n, font=f, fill=(20, 10, 10), stroke_width=2, stroke_fill=(255, 250, 235))
    im.save(KOK + f'_tmp/sehir_yeni/{ad}_plan.png'); im.crop((400, 400, 1400, 1400)).save(KOK + f'_tmp/sehir_yeni/{ad}_plan_yakin.png')
