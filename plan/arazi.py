"""KOY ARAZISI (2026-12-19): sehir planinin altindaki yukseklik alani. Ham dunya (taban_<koy>.bin) + goreli kabartma (plato, kaya dagi, dere, gol, ucurum halkasi);
yollar kabartmayi yumusak rampayla izler, dereyi setle gecer (ustune ahsap kopru konur). Cikti sehir/<koy>_arazi.bin (Game._koy_arazi)."""
from sehir_ortak import *


def gurultu(X, Z, olcek, tohum):   # yumusak deger gurultusu -1..1
    r = np.random.default_rng(tohum).random((97, 97)).astype(np.float32); u, v = (X / olcek) % 97, (Z / olcek) % 97; return nd.map_coordinates(r, [v, u], order=3, mode='grid-wrap') * 2 - 1


class Arazi:
    def __init__(s, S, N=900, rs=2.):
        s.S, s.N, s.rs = S, N, rs; g = (np.arange(N) + .5) * rs - N * rs / 2; s.X, s.Z = np.meshgrid(g, g); s.D = np.hypot(s.X, s.Z); s.H = np.zeros_like(s.X); s.SU = np.zeros(s.X.shape, bool); s.OM = []; s.su = []; s.gol = []; s.KES = np.zeros_like(s.X)   # 1: ham dunyanin tepeleri silinir (deniz / koy)

    def gur(s, o, t): return gurultu(s.X + 5000, s.Z + 5000, o, t)

    def al(s, A, x, z):   # dizi orneklemesi (dogrusal)
        f = lambda q: (np.asarray(q, float) + s.N * s.rs / 2) / s.rs - .5; return nd.map_coordinates(A.astype(np.float32), [f(z), f(x)], order=1, mode='nearest')

    def h(s, x, z): return float(s.al(s.H, [x], [z])[0])

    def uzak(s, P):   # polyline'a uzaklik + en yakin noktanin sirasi
        P = np.asarray(P, float); d = np.full(s.X.shape, 1e9); k = np.zeros(s.X.shape)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            ab = b - a; t = np.clip(((s.X - a[0]) * ab[0] + (s.Z - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1); q = np.hypot(s.X - a[0] - ab[0] * t, s.Z - a[1] - ab[1] * t); y = q < d; d = np.where(y, q, d); k = np.where(y, i + t, k)
        return d, k

    def plato(s, uz, h, kenar=5., ekle=True):   # uz < 0 ic; dik kenar
        m = 1 - ss(-kenar, kenar, uz); s.H = s.H + h * m if ekle else s.H * (1 - m) + h * m

    def yollar(s, OM, sig=16., kesme=None):   # OM: [(noktalar, yari genislik)]; su kazilmadan once
        YH, YM = np.zeros_like(s.H), np.full(s.H.shape, -99.)
        for p, hw in OM:
            p = np.asarray(p, float); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; hh = s.al(s.H, p[:, 0], p[:, 1]); k = np.exp(-.5 * ((cum[:, None] - cum[None]) / sig) ** 2); hs = (k * hh).sum(1) / k.sum(1); s.OM.append((p, hw, hs))
            for j in range(len(p) - 1):
                q, r = p[j], p[j + 1]; pad = hw + 22; ix = lambda v: int(np.clip((v + s.N * s.rs / 2) / s.rs, 0, s.N)); k0 = (slice(ix(min(q[1], r[1]) - pad), ix(max(q[1], r[1]) + pad) + 1), slice(ix(min(q[0], r[0]) - pad), ix(max(q[0], r[0]) + pad) + 1)); ab = r - q
                if k0[0].stop <= k0[0].start or k0[1].stop <= k0[1].start: continue
                t = np.clip(((s.X[k0] - q[0]) * ab[0] + (s.Z[k0] - q[1]) * ab[1]) / max(ab @ ab, 1e-4), 0, 1); m = hw - np.hypot(s.X[k0] - q[0] - ab[0] * t, s.Z[k0] - q[1] - ab[1] * t); y = m > YM[k0]; YM[k0] = np.where(y, m, YM[k0]); YH[k0] = np.where(y, hs[j] + (hs[j + 1] - hs[j]) * t, YH[k0])
        w = ss(-18, -3, YM); s.YM = YM; s.once = s.H.copy(); s.H = YH * w + s.H * (1 - w)

    def dere(s, P, hw, dip, su, kiyi=6., kopru=True):   # P: noktalar; dip: goreli derinlik, su: goreli su yuzu; yol altinda set kalir
        P = egri(P, 8.); d, k = s.uzak(P); d = d + 3.5 * s.gur(26, 5); m = 1 - ss(hw - 1, hw + kiyi, d); s.SU |= d < hw + kiyi + 1; gec = []; g = np.ones_like(s.H)
        if kopru:
            for p, w_, hs in s.OM:
                cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; dd = s.al(d, p[:, 0], p[:, 1]); ic = dd < hw + kiyi * .7; i = 0
                while i < len(p):
                    if not ic[i]: i += 1; continue
                    j = i
                    while j + 1 < len(p) and ic[j + 1]: j += 1
                    a, b = max(i - 1, 0), min(j + 1, len(p) - 1)
                    if not 6 < cum[b] - cum[a] < 60:   # kopruyle gecilmeyecek kadar uzun: yol seddi kalir
                        for q in p[a:b + 1]: g = np.minimum(g, ss(w_ + 2, w_ + 7, np.hypot(s.X - q[0], s.Z - q[1])))
                    else: gec.append([*map(lambda v: round(float(v), 2), (p[a][0], p[a][1], hs[a] + .12, p[b][0], p[b][1], hs[b] + .12)), w_])
                    i = j + 1
        s.H = s.H * (1 - m * g) + dip * m * g
        s.su.append([[round(float(q[0]), 1), round(float(q[1]), 1), su, hw + kiyi + 3] for q in P]); return gec

    def govde(s, pay=3.):   # planin yasak alani: su, dik yamac, rampa
        S = s.S; H1 = s.al(s.H, S.X.ravel(), S.Z.ravel()).reshape(S.X.shape); gy_, gx_ = np.gradient(H1); dik = np.hypot(gx_, gy_) > .14; su = s.al(s.SU.astype(np.float32), S.X.ravel(), S.Z.ravel()).reshape(S.X.shape) > .3; S.DOLU |= nd.binary_dilation(dik, iterations=int(pay)) | su; s.H1 = H1; s.dik = dik

    def kiyi_yaz(s, ad):   # 2026-12-21 kullanici "cimen direkt suyun altina giriyor": koy suyunun kiyi haritasi (1 = su cizgisi, 0 = cayir, ~7 m)
        from PIL import Image   # oyun bunu harita parsellerinin kiyi katmaniyla ayni sekilde kullanir: islak camur -> cakil -> seyrelen ot, suya yakin ot yok
        d = nd.distance_transform_edt(~s.SU) * s.rs; k = np.clip(1 - d / 7., 0, 1) ** 1.3
        Image.fromarray((k * 255).astype(np.uint8)).save(KOK + f'godot/data/world/sehir/{ad}_kiyi.png')

    def yaz(s, ad, R, gecis=60.):
        T = np.fromfile(KOK + f'_tmp/sehir/taban_{ad}.bin', '<f4').reshape(500, 500); f = lambda q: (q + 1000) / 4 - .5; base = nd.map_coordinates(T, [f(s.Z), f(s.X)], order=1, mode='nearest'); c = float(T[250, 250]); base = base * (1 - s.KES) + c * s.KES; m = 1 - ss(R - gecis, R, s.D); O = (base + s.H * m).astype('<f4')
        O.tofile(KOK + f'godot/data/world/sehir/{ad}_arazi.bin'); s.kiyi_yaz(ad)
        s.ds = nd.distance_transform_edt(~s.SU) * s.rs; json.dump(dict(n=s.N, res=s.rs, fade=8.), open(KOK + f'godot/data/world/sehir/{ad}_arazi.json', 'w')); print(ad, 'taban', c, 'H', round(float(s.H.min()), 1), round(float(s.H.max()), 1), 'sinir', round(float(np.abs(base - c)[s.D < R - gecis].max()), 1)); return c   # s.ds: suya uzaklik (m), kiyi bitkisi kullanir (aciklama satir SONUNDA kalsin: araya girince json + return yorumda kaliyordu, koylerin suyu kurulmuyordu)


def yol_yaz(S, ad):
    f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]
    json.dump(dict(cadde={}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 10), z + b * k * math.cos(i * pi / 10)) for i in range(21)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 30 else (.25, .5, .78))]), open(KOK + f'godot/data/world/{ad}_yol.json', 'w'), separators=(',', ':'))


def lambalar(S, nm, ara=30.):
    for p, hw, t in S.YOL:
        if hw < 3.4: continue
        cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for i, u in enumerate(np.arange(14, cum[-1] - 8, ara)):
            c = np.array([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])]); d = np.array([np.interp(u + 1, cum, p[:, 0]), np.interp(u + 1, cum, p[:, 1])]) - c; n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6) * (1 if i % 2 else -1); q = c + n * (hw - .4)
            if S.mes(*(c + n * (hw + 1.5))) < 0: S.ESY.append([nm, round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(-n[0], -n[1]), 3)])
