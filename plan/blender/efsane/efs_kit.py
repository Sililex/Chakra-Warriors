"""Efsane yolları: katı, köşeli parçaların üreteci. numpy'de hareket kurulur, Blender ağ + glb yazar. Birim metre, ileri +Y, yukarı +Z (oyunda -Z / +Y).
Her parça: SABİT köşe düzenli kare dizisi; köşe hızı UV'de (oyundaki kare oynatıcı iki kare arasını tam doğrusal götürür), tutulan karede hız 0.
Çıktı yalnız _tmp/efsane_yeni/godot/... altına (oyun klasörüne yazmaz)."""
import os, sys, json, math
import numpy as np
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); TMP = K + '/_tmp/efsane_yeni'
CIK = TMP + '/godot/assets/fx_bl/efsane'; VERI = TMP + '/godot/data/efsane_madde.json'; NPZ = TMP + '/npz'
BEYAZ, SARI, TUR, KIZ, KOR = 0, 1, 2, 3, 4
TP = 2 * np.pi
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
lin = lambda a, b, x: np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)


def sak(a, b, t, tas=.12):
    """ŞAK: hızlanarak kapanır / açılır, biraz taşar, oturur (0..1). tas = taşma payı"""
    u = float(lin(a, b, t)); v = u ** 2.6 if u < .62 else None
    if v is not None: return v / .62 ** 2.6 * (1 + tas) if u < .62 else 1
    w = (u - .62) / .38; return 1 + tas * (1 - w) * math.cos(w * math.pi * .5)


def firla(a, b, t): u = float(lin(a, b, t)); return 1 - (1 - u) ** 3


# ------------------------------------------------ dönüşüm
def I(): return np.eye(4)
def T(x, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None): m = np.eye(4); m[0, 0] = x; m[1, 1] = x if y is None else y; m[2, 2] = x if z is None else z; return m
def _r(i, j, d): a = math.radians(d); m = np.eye(4); m[i, i] = m[j, j] = math.cos(a); m[i, j] = -math.sin(a); m[j, i] = math.sin(a); return m
def RX(d): return _r(1, 2, d)
def RZ(d): return _r(0, 1, d)
def RY(d): return _r(2, 0, d)
def REK(v, d):
    v = np.array(v, float); v /= np.linalg.norm(v); a = math.radians(d); k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); m = np.eye(4); m[:3, :3] = np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k; return m


# ------------------------------------------------ ağlar: (V, [(yüz, renk, ışık)])
class Ag:
    def __init__(s): s.V = []; s.F = []; s.H = []          # H: kontur yüzleri
    def n(s, *p): s.V.append(tuple(float(x) for x in p)); return len(s.V) - 1
    def f(s, idx, renk, isik=1): s.F.append((tuple(idx), renk, isik))
    def kat(s, o, M=None):
        b = len(s.V); P = np.array(o.V); P = P if M is None else P @ M[:3, :3].T + M[:3, 3]; s.V += [tuple(p) for p in P]
        s.F += [(tuple(i + b for i in f), r, l) for f, r, l in o.F]; s.H += [tuple(i + b for i in f) for f in o.H]; return s
    def kontur(s, d):
        """gövdenin dış kabuğu: köşeler dışa d kadar, yüzler ters"""
        V = np.array(s.V); ky = {}; N = {}
        for i, v in enumerate(V): ky.setdefault(tuple(np.round(v, 5)), []).append(i)
        for f, _, _ in s.F:
            p = V[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); L = np.linalg.norm(n)
            if L < 1e-12: continue
            n = n / L
            for i in f:
                k = tuple(np.round(V[i], 5)); l = N.setdefault(k, [])
                if not any(np.dot(n, q) > .985 for q in l): l.append(n)
        yer = {}
        for k, l in N.items():
            A = np.array(l); x = np.linalg.lstsq(A, np.full(len(A), d), rcond=None)[0]; L = np.linalg.norm(x); yer[k] = s.n(*(np.array(k) + x * min(1, 2.2 * d / max(L, 1e-9))))
        for f, _, _ in list(s.F): s.H.append(tuple(yer[tuple(np.round(V[i], 5))] for i in f)[::-1])
        return s


def prizma(pts, y0, y1, on=KIZ, arka=None, yan=KOR, isik=1):
    """XZ düzleminde saat yönü tersine çokgen (öne bakan yüz -Y tarafı), Y boyunca kalınlık"""
    a = Ag(); n = len(pts); A = [a.n(x, y0, z) for x, z in pts]; B = [a.n(x, y1, z) for x, z in pts]; a.f(A, on, isik); a.f(B[::-1], on if arka is None else arka, isik)
    for i in range(n): j = (i + 1) % n; a.f((A[j], A[i], B[i], B[j]), yan if not isinstance(yan, (list, tuple)) else yan[i], isik)
    return a


def levha(w, h, th=.05, cer=.09, on=KIZ, cerceve=BEYAZ, yan=TUR, motif='baklava', mr=TUR, kont=.018, dip=0.):
    """kapı kanadı: menteşe kenarı x=0, genişlik +X, yükseklik +Z (dip'ten). İki yüzü de çerçeveli, ortada motif; hepsi aynı yüzeyde bölünmüş (titreme yok)"""
    a = Ag(); x0, x1, z0, z1 = 0., w, dip, dip + h; c = min(cer, w * .3); cx, cz = w / 2, dip + h / 2; m = min(w - 2 * c, h - 2 * c) * .34; mz = m * (1.7 if motif == 'baklava' else 1)
    for y, t in ((-th / 2, 0), (th / 2, 1)):
        D = [a.n(x0, y, z0), a.n(x1, y, z0), a.n(x1, y, z1), a.n(x0, y, z1)]; E = [a.n(x0 + c, y, z0 + c), a.n(x1 - c, y, z0 + c), a.n(x1 - c, y, z1 - c), a.n(x0 + c, y, z1 - c)]; q = (lambda f: f) if t == 0 else (lambda f: f[::-1])
        for i in range(4): j = (i + 1) % 4; a.f(q((D[i], D[j], E[j], E[i])), cerceve)
        if motif:
            B = [a.n(cx, y, cz - mz), a.n(cx + m, y, cz), a.n(cx, y, cz + mz), a.n(cx - m, y, cz)]
            a.f(q((E[0], E[1], B[0])), on); a.f(q((E[1], E[2], B[1])), on); a.f(q((E[2], E[3], B[2])), on); a.f(q((E[3], E[0], B[3])), on)
            for i, (e, b0, b1) in enumerate(((1, 0, 1), (2, 1, 2), (3, 2, 3), (0, 3, 0))): a.f(q((E[e], B[b1], B[b0])), on)
            a.f(q(B), mr)
        else: a.f(q(E), on)
    A = [0, 1, 2, 3]; o = 12 if motif else 8; B = [i + o for i in A]
    for i in range(4): j = (i + 1) % 4; a.f((A[j], A[i], B[i], B[j]), yan)
    k = Ag(); d = kont; P = [(x0 - d, -th / 2 - d, z0 - d), (x1 + d, -th / 2 - d, z0 - d), (x1 + d, -th / 2 - d, z1 + d), (x0 - d, -th / 2 - d, z1 + d)]; P += [(x, th / 2 + d, z) for x, _, z in P]; b = len(a.V); [a.n(*p) for p in P]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)): a.H.append(tuple(i + b for i in f)[::-1])
    return a


def boru(r, z0, z1, n=6, renk=BEYAZ, uc=None, kont=0., r1=None):
    """dik prizma (menteşe boğumu, çivi, direk); r1 verilirse konik"""
    a = Ag(); r1 = r if r1 is None else r1; A = [a.n(r * math.cos(TP * i / n), r * math.sin(TP * i / n), z0) for i in range(n)]; B = [a.n(r1 * math.cos(TP * i / n), r1 * math.sin(TP * i / n), z1) for i in range(n)]
    for i in range(n): j = (i + 1) % n; a.f((A[i], A[j], B[j], B[i]), renk)
    a.f(A[::-1], renk if uc is None else uc); a.f(B, renk if uc is None else uc)
    return a.kontur(kont) if kont else a


def kutu(w, d, h, renk=KIZ, yan=None, kont=0., z0=0.):
    a = Ag(); P = [a.n(x * w / 2, y * d / 2, z0 + z * h) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; y = renk if yan is None else yan
    a.f((0, 3, 2, 1), renk); a.f((4, 5, 6, 7), renk)
    for i in range(4): j = (i + 1) % 4; a.f((i, j, j + 4, i + 4), y)
    return a.kontur(kont) if kont else a


def kiymik(L=.3, w=.07, renk=KIZ, uc=BEYAZ, kont=.012):
    """üç yüzlü sivri parça, +Y boyunca"""
    a = Ag(); t = a.n(0, L * .65, 0); q = a.n(0, -L * .35, 0); r = [a.n(w * math.cos(TP * i / 3), 0, w * math.sin(TP * i / 3)) for i in range(3)]
    for i in range(3): j = (i + 1) % 3; a.f((r[i], t, r[j]), renk); a.f((r[j], q, r[i]), uc)
    return a.kontur(kont)


def plaka(pts, th=.04, ic=.72, on=KIZ, cerceve=BEYAZ, yan=TUR, mr=TUR, moy=.0, kont=.014, ayri=None):
    """dışbükey çokgen levha (XZ düzlemi, saat yönü tersi): çerçeve + iç yüz + ortada küçük baklava (moy = yarıçap). İki yüzü aynı yüzeyde bölünmüş"""
    a = Ag(); P = np.array(pts, float); n = len(P); c = P.mean(0); Q = c + (P - c) * ic; g = []
    for y, t in ((-th / 2, 0), (th / 2, 1)):
        q = (lambda f: f) if t == 0 else (lambda f: f[::-1]); D = [a.n(x, y, z) for x, z in P]; E = [a.n(x, y, z) for x, z in Q]; g.append(D)
        for i in range(n): j = (i + 1) % n; a.f(q((D[i], D[j], E[j], E[i])), cerceve)
        if moy > 0:
            M = c + (P - c) / np.linalg.norm(P - c, axis=1)[:, None] * moy; B = [a.n(x, y, z) for x, z in M]
            for i in range(n): j = (i + 1) % n; a.f(q((E[i], E[j], B[j], B[i])), on if ayri is None or i % 2 == 0 else ayri)
            a.f(q(B), mr)
        else: a.f(q(E), on)
    A, B = g; ns = len(a.F)
    for i in range(n): j = (i + 1) % n; a.f((A[j], A[i], B[i], B[j]), yan)
    # kontur kabuğu
    N = []
    for i in range(n): e = P[(i + 1) % n] - P[i]; e /= np.linalg.norm(e); N.append((e[1], -e[0]))
    H = []
    for i in range(n): m = np.linalg.solve(np.array([N[i - 1], N[i]]), [kont, kont]); L = np.linalg.norm(m); H.append(P[i] + m * min(1, 2.5 * kont / L))
    d = th / 2 + kont; A = [a.n(x, -d, z) for x, z in H]; B = [a.n(x, d, z) for x, z in H]; a.H += [tuple(A[::-1]), tuple(B)] + [(A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]) for i in range(n)]
    return a


def igne(r, z0, zm, z1, n=4, renk=BEYAZ, alt=TUR, kont=.012):
    """iki ucu sivri dik çivi (en geniş yer zm)"""
    a = Ag(); R = [a.n(r * math.cos(TP * i / n), r * math.sin(TP * i / n), zm) for i in range(n)]; b = a.n(0, 0, z0); t = a.n(0, 0, z1)
    for i in range(n): j = (i + 1) % n; a.f((R[i], R[j], t), renk); a.f((R[j], R[i], b), alt)
    return a.kontur(kont)


# ------------------------------------------------ hareketli gövdeler
class Govde:
    """katı parça: ag + M(t)"""
    def __init__(s, ag, M, sok=.5): s.ag = ag; s.M = M; s.sok = sok
    def V(s, t): P = np.array(s.ag.V); M = s.M(t); return P @ M[:3, :3].T + M[:3, 3]


class Serit:
    """biçim değiştiren parça: nokta(t) -> V (sabit sayıda), yüzler ag'dan"""
    def __init__(s, ag, V, sok=.5): s.ag = ag; s._V = V; s.sok = sok
    def V(s, t): return np.asarray(s._V(t), float)


def yay_kesik(r, bas, son, gen, egim=0., n=20, z=0., renk=(BEYAZ, TUR, KIZ), kal=.05, oran=(.30, .52), kont=.03):
    """kesik yayı: katı üç bantlı hilal. bas(t), son(t): yayın kuyruğu ve ucu (derece, 0 = ileri +Y, + = sola); gen(t) = en geniş yer"""
    a = Ag(); m = 6
    # kesit köşeleri: 0 dış keskin, 1 üst bant sınırı, 2 üst bant sınırı2, 3 iç üst, 4 iç alt, 5.. alt bantlar aynı; basitlik: üst ve alt yüz üç bant, iç kenar dar yüz
    ky = 7; [a.n(0, 0, 0) for _ in range(ky * (n + 1))]; ix = lambda i, k: i * ky + k
    for i in range(n):
        q = lambda k0, k1, c: a.f((ix(i, k0), ix(i + 1, k0), ix(i + 1, k1), ix(i, k1)), c, 0)
        q(0, 1, renk[0]); q(1, 2, renk[1]); q(2, 3, renk[2]); q(3, 4, renk[2]); q(4, 5, renk[2]); q(5, 6, renk[1]); q(6, 0, renk[0])
    h0 = len(a.V); [a.n(0, 0, 0) for _ in range(4 * (n + 1))]; hx = lambda i, k: h0 + i * 4 + k % 4
    for i in range(n):
        for k in range(4): a.H.append((hx(i, k), hx(i, k + 1), hx(i + 1, k + 1), hx(i + 1, k)))
    E = REK((0, 1, 0), egim)[:3, :3]
    gm = max(gen(t) for t in np.linspace(0, .6, 121))
    def V(t):
        if gen(t) < .035 * gm: return np.zeros((ky * (n + 1) + 4 * (n + 1), 3)) + [0, 0, z]
        A = np.radians(np.linspace(bas(t), son(t), n + 1)); u = np.linspace(0, 1, n + 1); g = gen(t) * np.sin(np.pi * np.clip(u, 0, 1) ** .72) ** .8 + 1e-4; K_ = kal * g / gm
        d = np.stack([-np.sin(A), np.cos(A), 0 * A], 1); o = []; H = []; zz = np.array([0, 0, 1.])
        for i in range(n + 1):
            R0 = r; p = lambda s, z_: d[i] * (R0 - g[i] * s) + zz * z_
            o += [p(0, 0), p(oran[0], K_[i]), p(oran[1], K_[i]), p(1, K_[i] * .6), p(1, -K_[i] * .6), p(oran[1], -K_[i]), p(oran[0], -K_[i])]
            c = kont * min(1, g[i] / gm * 3); H += [p(0, 0) + d[i] * c, p(.5, K_[i] + c), p(1, 0) - d[i] * c, p(.5, -K_[i] - c)]
        return np.array(o + H) @ E.T + [0, 0, z]
    tt = max(np.linspace(0, .6, 61), key=lambda t: abs(son(t) - bas(t)) * gen(t)); M = V(tt)          # sağa giden yayda yüz yönü çevrilir
    if sum(np.dot(M[f[0]], np.cross(M[f[j]], M[f[j + 1]])) for f, _, _ in a.F for j in (1, 2)) < 0: a.F = [(f[::-1], r_, l) for f, r_, l in a.F]; a.H = [f[::-1] for f in a.H]
    return Serit(a, V)


def yarik(N, eks, yc, kat=((BEYAZ, .035), (TUR, .075), (KOR, .095)), ic=(KOR, KIZ), dis=None, m=5, yas=1.):
    """havadaki yırtık / kesik çizgisi: iç içe kabuklar. Çekirdek önden, kabuklar yalnız arka yüzünden görünür: hangi açıdan bakılırsa bakılsın kenarı parlak,
    içi koyu bir yarık. eks(t) -> N x 3 eksen, yc(t) -> N çekirdek yarıçapı (uçlarda 0), dis: halkaların diş çarpanı, yas: Z'de yassılık"""
    a = Ag(); L = 1 + len(kat); dis = np.ones(N) if dis is None else np.asarray(dis, float); [a.n(0, 0, 0) for _ in range(L * N * m)]; ix = lambda k, i, j: (k * N + i) * m + j % m
    for i in range(N - 1):
        for j in range(m): a.f((ix(0, i, j), ix(0, i, j + 1), ix(0, i + 1, j + 1), ix(0, i + 1, j)), ic[j == 1], 0)
    for k, (rk, _) in enumerate(kat, 1):
        for i in range(N - 1):
            for j in range(m): a.f((ix(k, i, j), ix(k, i + 1, j), ix(k, i + 1, j + 1), ix(k, i, j + 1)), rk, 0)
    A = TP * np.arange(m) / m
    def V(t):
        E = np.asarray(eks(t), float); r = np.asarray(yc(t), float); d = E[-1] - E[0]; Lb = np.linalg.norm(d)
        if Lb < 1e-3 or r.max() <= 0: return np.zeros((L * N * m, 3)) + E.mean(0)
        d /= Lb; u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [0, 1., 0]); u /= np.linalg.norm(u); w = np.cross(d, u); uc = np.clip(np.minimum(np.arange(N), np.arange(N)[::-1]) / 2., 0, 1); o = []; q = min(1, r.max() / .02)
        for k in range(L):
            e = 0 if k == 0 else kat[k - 1][1] * q; R = np.maximum(r, 0) * dis + e * (.25 + .75 * uc) * (uc > 0); F_ = E + np.outer(np.linspace(-1, 1, N), d) * e * 2.2
            o.append(F_[:, None, :] + R[:, None, None] * (np.cos(A)[None, :, None] * u + np.sin(A)[None, :, None] * w))
        o = np.concatenate([x.reshape(-1, 3) for x in o]); c = E.mean(0); o[:, 2] = c[2] + (o[:, 2] - c[2]) * yas if yas != 1 else o[:, 2]; return o
    M = V(.05); s = sum(np.dot(M[f[0]] - M.mean(0), np.cross(M[f[1]] - M.mean(0), M[f[2]] - M.mean(0))) for f, _, _ in a.F[:(N - 1) * m])
    if s < 0: a.F = [(f[::-1], r, l) for f, r, l in a.F]
    g = Serit(a, V); g.katli = 1; return g


# ------------------------------------------------ parça -> kareler
def kareler(sure, gov, fps=24, tut=(), dongu=False, ek=()):
    """kare zamanları: hareketli yerde fps, 'tut' aralıklarında tek kare. -> [(t, V, HIZ)], yüz, renk"""
    t = [0.]; n = int(round(sure * fps)); Z = [i * sure / n for i in range(n + 1)] + list(ek) + [x for a in tut for x in a]; Z = sorted(set(round(x, 4) for x in Z if 0 <= x <= sure))
    Z = [x for x in Z if not any(a + 1e-4 < x < b - 1e-4 for a, b in tut)]; t = [Z[0]]
    for x in Z[1:]:
        if x - t[-1] > .006: t.append(x)
    F = []; C = []; H = []; o = 0
    for g in gov:
        F += [tuple(i + o for i in f) for f, _, _ in g.ag.F] + [tuple(i + o for i in f) for f in g.ag.H]; C += [(r / 4., l, g.sok, 1.) for _, r, l in g.ag.F] + [(1., 0, g.sok, 0.)] * len(g.ag.H); o += len(g.ag.V)
    P = [np.vstack([g.V(x) for g in gov]) for x in t]; kr = []
    for i in range(len(t) - 1):
        d = t[i + 1] - t[i]; kr.append((t[i], P[i], (P[i + 1] - P[i]) / d))
    if not dongu: kr.append((t[-1], P[-1], P[-1] * 0))
    M = P[len(P) // 2]; hc = lambda L: sum(np.dot(M[f[0]], np.cross(M[f[j]], M[f[j + 1]])) for f in L for j in range(1, len(f) - 1)) / 6; o = 0
    for i, g in enumerate(gov):
        a = [tuple(k + o for k in f) for f, _, _ in g.ag.F]; b = [tuple(k + o for k in f) for f in g.ag.H]; o += len(g.ag.V)
        if getattr(g, 'katli', 0): continue          # iç içe kabuk: ters yüz bilerek
        if hc(a) < -1e-9 or hc(b) > 1e-9: print('  YÖN TERS gövde', i, round(hc(a), 6), round(hc(b), 6))
    return kr, F, C


class Teknik:
    def __init__(s, kid, renk): s.kid = kid; s.renk = renk; s.p = {}; s.k = {}; s.pr = {}
    def parca(s, ad, sure, gov, fps=24, tut=(), dongu=False, ek=(), yirt_bas=.999, son=.02, renk=None):
        if renk: s.pr[ad] = renk          # parçanın kendi paleti (toprak gibi)
        kr, F, C = kareler(sure, gov, fps, tut, dongu, ek); s.k[ad] = (kr, F, C)
        s.p[ad] = dict(kare=len(kr), sure=sure + (0 if dongu else son), dongu=dongu, zaman=[round(k[0], 4) for k in kr], katman=0, dil_boy=.0, yirt_bas=yirt_bas, madde='kati', ek=[.30, .52, 0, 0], ucgen=int(sum(len(f) - 2 for f in F))); return s

    def _renk(s):
        sys.path.insert(0, K + '/plan/blender/katon'); import importlib; m = importlib.import_module('madde'); f = lambda hx: dict(zip(('c_beyaz', 'c_sari', 'c_turuncu', 'c_kizil', 'c_kor'), [m.ters(h) for h in hx])); return dict(f(s.renk), **{'@' + a: f(h) for a, h in s.pr.items()})

    def bitir(s, blender=True):
        for d in (CIK, NPZ, os.path.dirname(VERI)): os.makedirs(d, exist_ok=True)
        try: rn = s._renk(); json.dump(rn, open('%s/%s_renk.json' % (NPZ, s.kid), 'w'))
        except ImportError: rn = json.load(open('%s/%s_renk.json' % (NPZ, s.kid)))          # Blender'ın pythonunda PIL yok: önce düz python koşusu yazar
        for ad, a in s.p.items(): a.update(rn.get('@' + ad) or {k: v for k, v in rn.items() if k[0] != '@'})
        D = {}; obs = []
        if blender:
            import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); mt = bpy.data.materials.new('efsane'); mt.use_nodes = True
        for ad, (kr, F, C) in s.k.items():
            C_ = np.array(C, np.float32); FA = F; ZN = [k[0] for k in kr] + [s.p[ad]['sure']]
            for n, (t, P, H) in enumerate(kr):
                # bu karede ve sonrakine giderken noktaya inmiş yüzler yazılmaz (doğmamış / bitmiş taş); ışıksız yüzlerin ve konturun köşeleri ortak
                P2 = P + H * (ZN[n + 1] - ZN[n]); b_ = lambda f, X: np.ptp(X[list(f)], 0).max() > 2e-3; sec = [m for m, f in enumerate(FA) if b_(f, P) or b_(f, P2)] or [0]; F = [FA[m] for m in sec]; Cs = C_[sec]
                ky = {}; li = []; FY = []; kf = []
                for m, f in enumerate(F):
                    y = []
                    for v in f:
                        k = (v, tuple(Cs[m])) if Cs[m][1] < .5 else (v, m, 'i')
                        if k not in ky: ky[k] = len(li); li.append(v); kf.append(m)
                        y.append(ky[k])
                    FY.append(y)
                li = np.array(li); kf = np.array(kf); tri = np.array([(f[0], f[j], f[j + 1]) for f in FY for j in range(1, len(f) - 1)], np.int32)
                co = P[li]; hz = H[li]; q = np.zeros((len(F), 3))
                for i, f in enumerate(F):          # Newell: dejenere kenarlı yüzde de yön
                    a = P[list(f)]; q[i] = np.cross(a, np.roll(a, -1, 0)).sum(0)
                q /= np.linalg.norm(q, axis=1)[:, None] + 1e-12; nr = q[kf]; nr[Cs[kf][:, 1] < .5] = (0, 0, 1); c = Cs[kf]; yz = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
                nm = '%s_%02d' % (ad, n); D[nm + '/v'] = np.hstack([yz(co), yz(nr), hz[:, :1], 1 - hz[:, 1:2], hz[:, 2:], np.ones((len(co), 1)), c]).astype(np.float32); D[nm + '/i'] = tri
                if blender:
                    me = bpy.data.meshes.new(nm); me.from_pydata(co.tolist(), [], FY); me.update(); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', c.ravel())
                    dz = np.array([v for f in FY for v in f]); l = me.uv_layers.new(name='V0'); l.data.foreach_set('uv', hz[dz, :2].astype(np.float32).ravel()); l = me.uv_layers.new(name='V1'); l.data.foreach_set('uv', np.stack([hz[dz, 2], 0 * hz[dz, 2]], 1).astype(np.float32).ravel())
                    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices([tuple(x) for x in np.where(np.abs(nr).sum(1, keepdims=True) > .1, nr, [0, 0, 1])]); me.materials.append(mt)
                    o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
        np.savez_compressed('%s/%s.npz' % (NPZ, s.kid), **D); json.dump(s.p, open('%s/%s.json' % (NPZ, s.kid), 'w'))
        if blender:
            for o in obs: o.select_set(True)
            y = '%s/%s.glb' % (CIK, s.kid); bpy.ops.export_scene.gltf(filepath=y, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_normals=True, export_tangents=False, export_morph=False); sikistir(y)
            v = json.load(open(VERI, encoding='utf8')) if os.path.exists(VERI) else {}; v[s.kid] = s.p; json.dump(v, open(VERI, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
            print('CIKTI %s: %s | %.2f MB' % (s.kid, ', '.join('%s %dk %du' % (a, q['kare'], q['ucgen']) for a, q in s.p.items()), os.path.getsize(y) / 1e6), flush=True)
        else: print('DENEME %s: %s' % (s.kid, ', '.join('%s %dk %du' % (a, q['kare'], q['ucgen']) for a, q in s.p.items())))


def sikistir(y):
    """glb: köşe rengi 16 bayt yerine 4 bayt (5 düz renk sırası, kayıp yok)"""
    import struct
    b = open(y, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; o = bytearray(); V = []; A = j['accessors']; renk = {p['attributes']['COLOR_0'] for m in j['meshes'] for p in m['primitives']}
    for i, a in enumerate(A):
        v = j['bufferViews'][a['bufferView']]; d = B[v.get('byteOffset', 0) + a.get('byteOffset', 0):][:v['byteLength']]; a.pop('byteOffset', 0)
        if i in renk and a['componentType'] == 5126: d = np.round(np.frombuffer(d, '<f4') * 255).astype(np.uint8).tobytes(); assert a['type'] == 'VEC4'; a.update(componentType=5121, normalized=True); a.pop('min', 0); a.pop('max', 0)
        o += b'\0' * (-len(o) % 4); w = dict(buffer=0, byteOffset=len(o), byteLength=len(d)); w.update({k: v[k] for k in ('target',) if k in v}); a['bufferView'] = i; V.append(w); o += d
    o += b'\0' * (-len(o) % 4); j['bufferViews'] = V; j['buffers'] = [dict(byteLength=len(o))]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(y, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(o)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(o), 0x004E4942) + bytes(o))


def calistir(g):
    """python betik.py [id..] = yalnız önizleme verisi (Blender'sız deneme); blender -b --python betik.py -- [id..] = glb"""
    try: import bpy; bl = True; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    except ImportError: bl = False; a = sys.argv[1:]
    for ad, fn in [(k, v) for k, v in g.items() if k.startswith('j_')]:
        if not a or ad[2:] in a: fn().bitir(bl)
