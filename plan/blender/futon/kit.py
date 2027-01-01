"""FUTON (Raiton kitinin kopyası) çizim takımı (Blender içinde numpy + bpy). Yalnız araç: biçim, ritim, renk her jutsunun kendi betiğinde (grup*.py).
Şimşek = opak katı gövde: beyaz öz + renk bandı + koyu kontur. Bant ve kontur, özü saran büyütülmüş kabuklardır; gölgelendirici
kabukların yalnız arka yüzünü çizer (her açıdan keskin kenar, saydam katman / hale yok).
Köşe: COLOR.r = ton (0 beyaz öz .. 4 kontur, /8), g = kopma sırası, b = kabuk mu, a = nabız payı ; UV = (gövde boyunca yer, rastgele).
Birim metre, ileri +Y, yukarı +Z (glTF çıkışında ileri -Z). Çıktı: _tmp/futon_storm/paket (godot ağacının aynası; godot/ altına yazmaz)."""
import os, json, math, sys
import numpy as np
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TMP = K + '/_tmp/futon_storm'; PAK = TMP + '/paket'
GLB = PAK + '/assets/fx_bl/futon'; VERI = PAK + '/data/futon_madde.json'; NPZ = TMP + '/npz'
for d in (GLB, PAK + '/data', NPZ): os.makedirs(d, exist_ok=True)
try: import bpy
except ImportError: bpy = None

ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
birim = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
V3 = lambda *a: np.array(a, float)


# ------------------------------------------------------------------ renk: ekranda görünen renk -> oyunun ton eğrisinin tersi
_T = None
def ters(hx):
    global _T
    if _T is None:
        L = np.load(TMP + '/lut.npy')            # [b][g][r] 16^3 (oyunda ölçülen renk eğrisi; cek.py lut ile çıkarıldı)
        n = 61; g = np.linspace(0, 15, n); i = np.minimum(g.astype(int), 14); f = g - i
        for e in range(3):
            A0 = np.take(L, i, e); A1 = np.take(L, i + 1, e); s = [1] * 4; s[e] = n; w = f.reshape(s); L = A0 * (1 - w) + A1 * w
        b, gg, r = np.meshgrid(g, g, g, indexing='ij'); _T = (L.reshape(-1, 3), .003 * 2000 ** (np.stack([r, gg, b], -1).reshape(-1, 3) / 15.))
    h = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
    e = ((_T[0] - h) ** 2 * [1., 1.4, .8]).sum(1) + 1e-6 * np.log(_T[1].max(1) + 1); return [round(float(x), 4) for x in _T[1][e.argmin()]]


# ------------------------------------------------------------------ yollar
def kirik(a, b, n, amp, r, uc=(0., 0.), duz=.35, taban=None):
    """a'dan b'ye az sayıda iri kırık: köşeler sırayla iki yana, aralıklar eşit değil. uc = uçlardaki sapma payı"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = birim(b - a); L = np.linalg.norm(b - a)
    yan = np.cross(d, taban if taban is not None else ([0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])); yan = birim(yan); dik = np.cross(yan, d)
    u = np.r_[0, np.cumsum(r.uniform(.45, 1.5, n))]; u /= u[-1]; s = r.choice([-1, 1]); P = []
    for i, k in enumerate(u):
        z = 0 if i in (0, n) else 1; g = amp * r.uniform(.45, 1.) * s * z; s = -s
        P.append(a + (b - a) * k + yan * g + dik * amp * duz * r.uniform(-1, 1) * z)
    P = np.array(P); P[0] += yan * uc[0]; P[-1] += yan * uc[1]; return P


def boyunca(yol, n, amp, r, duz=.6):
    """kıvrık bir yolu kırık şimşeğe çevirir"""
    yol = np.asarray(yol, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]
    u = np.r_[0, np.cumsum(r.uniform(.5, 1.45, n))]; u *= L[-1] / u[-1]; P = np.stack([np.interp(u, L, yol[:, i]) for i in range(3)], 1)
    T = birim(np.gradient(P, axis=0)); Y = np.cross(T, [0, 0, 1.]); k = np.linalg.norm(Y, axis=1) < .15; Y[k] = [1, 0, 0]; Y = birim(Y); D = np.cross(Y, T); s = r.choice([-1, 1])
    for i in range(1, n): P[i] += Y[i] * amp * s * r.uniform(.4, 1) + D[i] * amp * duz * r.uniform(-1, 1); s = -s
    return P


def kes(yol, a, b):
    """yolun [a,b] oranındaki parçası"""
    yol = np.asarray(yol, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]; t0, t1 = a * L[-1], b * L[-1]
    u = np.r_[t0, L[(L > t0 + 1e-6) & (L < t1 - 1e-6)], t1]; return np.stack([np.interp(u, L, yol[:, i]) for i in range(yol.shape[1])], 1)


def lichtenberg(R, kol, r, adim=.2, nokta=420, ic=.25, etki=1.4, kill=.32, don=.25, sekil=None):
    """gerçek deşarj deseni: boşluğa doğru dallanarak büyüyen ağaç. -> [(yol[n,2], kalınlık[n], doğum sırası 0..1)]"""
    a = r.uniform(0, 2 * np.pi, nokta); q = R * np.sqrt(r.uniform((ic / R) ** 2, 1, nokta)); A = np.stack([np.cos(a) * q, np.sin(a) * q], 1)
    if sekil is not None: A = A[sekil(A)]
    a0 = r.uniform(0, 6.28); N = [np.array([np.cos(a0 + 6.2832 * k / kol + r.uniform(-.2, .2)), np.sin(a0 + 6.2832 * k / kol + r.uniform(-.2, .2))]) * ic * .5 for k in range(kol)]; pr = [-1] * kol; nes = [0] * kol
    for g in range(1, 90):
        if len(A) == 0: break
        Q = np.array(N); d = np.linalg.norm(A[:, None] - Q[None], axis=2); j = d.argmin(1); m = d[np.arange(len(A)), j]; yeni = 0
        for i in np.unique(j[m < etki]):
            v = birim((A[(j == i) & (m < etki)] - Q[i])).mean(0) + r.normal(0, don, 2); v = birim(v); y = Q[i] + v * adim
            if np.min(np.linalg.norm(Q - y, axis=1)) < adim * .45: continue
            N.append(y); pr.append(int(i)); nes.append(g); yeni += 1
        Q = np.array(N); A = A[np.linalg.norm(A[:, None] - Q[None], axis=2).min(1) > kill]
        if not yeni: break
    n = len(N); cc = [[] for _ in range(n)]; ag = np.ones(n)
    for i in range(n - 1, -1, -1):
        if pr[i] >= 0: cc[pr[i]].append(i); ag[pr[i]] += ag[i]
    out = []; yig = [(i, None) for i in range(kol)]; gm = max(nes)
    while yig:
        i, onc = yig.pop(); zin = [onc] if onc is not None else []
        while True:
            zin.append(i); c = sorted(cc[i], key=lambda k: -ag[k])
            if not c: break
            yig += [(k, i) for k in c[1:]]; i = c[0]
        if len(zin) > 1:
            w = ag[zin].astype(float)
            if onc is not None: w[0] = w[1]
            out.append((np.array([N[k] for k in zin]), np.sqrt(w / ag.max()), nes[zin[1]] / gm))
    return out


# ------------------------------------------------------------------ gövde
class Ag:
    """bir karenin ağı"""
    def __init__(s): s.V = []; s.F = []; s.C = []; s.U = []; s.n = 0

    def ekle(s, V, F, ton, kop=.5, kabuk=0., nab=0., u=None, rs=.5):
        n = len(V); s.V.append(np.asarray(V, float)); s.F += [tuple(int(i) + s.n for i in f) for f in F]; C = np.empty((n, 4)); C[:, 0] = np.asarray(ton) / 8.; C[:, 1] = kop; C[:, 2] = kabuk; C[:, 3] = nab
        s.C.append(C); U = np.empty((n, 2)); U[:, 0] = 0 if u is None else u; U[:, 1] = rs; s.U.append(U); s.n += n

    def boru(s, P, w, ton, kop, kabuk, nab=0., yan=4, rs=.5, don=.0, uz=0.):
        """çokgen kesitli kırık gövde; uz = uçları bu kadar ileri taşır (kontur ucu örtsün)"""
        P = np.array(P, float); w = np.broadcast_to(np.asarray(w, float), (len(P),)).copy()
        if uz: P[0] -= birim(P[1] - P[0]) * uz; P[-1] += birim(P[-1] - P[-2]) * uz
        t = birim(np.diff(P, axis=0)); n = len(P); X = np.cross(t[0], [0, 0, 1.] if abs(t[0][2]) < .9 else [1., 0, 0]); X = birim(X); H = []; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g /= g[-1] + 1e-9
        for i in range(n):
            a = t[max(0, i - 1)]; b = t[min(n - 2, i)]; m = birim(a + b) if np.linalg.norm(a + b) > .2 else a; X = birim(X - m * X.dot(m)); Y = np.cross(m, X)
            e = b - a; le = np.linalg.norm(e); gen = min(1.7, 1 / max(.35, math.sqrt(max(0, (1 + a.dot(b)) / 2)))); eb = e / le if le > 1e-3 else None
            for k in range(yan):
                q = don + 2 * math.pi * k / yan; o = X * math.cos(q) + Y * math.sin(q)
                if eb is not None: o = o + eb * o.dot(eb) * (gen - 1)          # köşede gönye: kırık sivri kalsın
                H.append(P[i] + o * w[i])
        F = [(i * yan + k, i * yan + (k + 1) % yan, (i + 1) * yan + (k + 1) % yan, (i + 1) * yan + k) for i in range(n - 1) for k in range(yan)]
        F += [tuple(range(yan))[::-1], tuple((n - 1) * yan + k for k in range(yan))]
        s.ekle(H, F, ton, kop, kabuk, nab, np.repeat(g, yan), rs)

    def ark(s, P, w, kop=.5, oz=.46, kon=.24, enaz=.008, kat=3, nab=1., rs=None, bant=1, yan=4, ton=0, sivri=(1, 1), sis=.0, kt=None):
        """şimşek: öz + açık bant + (kat 4: koyu bant) + kontur. w = yarı kalınlık (sayı ya da dizi). sivri = (baş, son) uçlar sıfıra iner.
        sis: kırıklar arasında karın yapar, kırıkta incelir (boru değil, bıçak bıçak parçalar)"""
        P = np.asarray(P, float); n = len(P)
        if n < 2 or np.linalg.norm(P[-1] - P[0]) < 1e-4 and n < 3: return
        w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w) if np.ndim(w) and len(w) != n else np.broadcast_to(np.asarray(w, float), (n,)).copy()
        if sis:
            Q = [P[0]]; q = [w[0] * (1 - sis * .5)]
            for i in range(n - 1): Q += [P[i] * .62 + P[i + 1] * .38, P[i + 1]]; q += [(w[i] * .62 + w[i + 1] * .38) * (1 + sis), w[i + 1] * (1 - sis * .5)]
            P = np.array(Q); w = np.array(q); n = len(P)
        if sivri[0]: w[0] = .004
        if sivri[1]: w[-1] = .004
        rs = (abs(math.sin(P[0].sum() * 91.7 + P[-1].sum() * 47.3)) % 1) if rs is None else rs; q = np.maximum(w * kon, np.minimum(enaz + w * .15, .02))
        s.boru(P, np.maximum(.002, w * (oz if kat < 4 else oz * .85)), ton, kop, 0, nab, yan, rs)
        if kat >= 4: s.boru(P, w * .74, 1 + ton, kop, 1, 0, yan, rs, uz=.006); s.boru(P, w, 2 + ton, kop, 1, 0, yan, rs, uz=.01)
        elif kat == 3: s.boru(P, w, bant + ton, kop, 1, 0, yan, rs, uz=.01)
        s.boru(P, w + q, (4 if kat > 2 else 3) if kt is None else kt, kop, 1, 0, yan, rs, uz=float(q.mean()))

    def dal(s, P, w, r, sans=.6, boy=.45, kop=.5, **o):
        """gövde + kırık köşelerinden, gelen yönü sürdürerek ayrılan yan dallar"""
        P = np.asarray(P, float); n = len(P); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w) if np.ndim(w) and len(w) != n else np.broadcast_to(np.asarray(w, float), (n,)); s.ark(P, w, kop, **o); L = np.linalg.norm(P[-1] - P[0])
        for i in range(1, n - 1):
            if r.uniform() > sans: continue
            d = birim(birim(P[i] - P[i - 1]) + r.normal(0, .28, 3)); l = L * boy * r.uniform(.35, 1) * (1 - .5 * i / n); q = kirik(P[i], P[i] + d * l, 2 + int(l > .7), l * .13, r); s.ark(q, np.linspace(.6, .2, len(q)) * w[i], min(.98, kop * .7), **dict(o, sivri=(0, 1), kat=2 if w[i] < .05 else o.get('kat', 3)))

    def kati(s, V, F, kon=.015, isik=(.35, -.45, .82), esik=(.62, .05), kop=.5, tonlar=(1, 2, 3), nab=0., kontur=True):
        """düz yüzlü katı parça: yüz yönüne göre üç keskin ton + kontur kabuğu"""
        V = np.asarray(V, float); L = birim(V3(*isik)); c = V.mean(0); W = []; G = []; T = []
        for f in F:
            q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); m = m / (np.linalg.norm(m) + 1e-9); f = list(f)
            if m.dot(q.mean(0) - c) < 0: f = f[::-1]; m = -m
            d = m.dot(L); t = tonlar[0] if d > esik[0] else tonlar[1] if d > esik[1] else tonlar[2]; G.append(tuple(range(len(W), len(W) + len(f)))); W += [V[i] for i in f]; T += [t] * len(f)
        s.ekle(W, G, np.array(T), kop, 0, nab)
        if kontur: k = V - c; l = np.linalg.norm(k, axis=1, keepdims=True) + 1e-9; s.ekle(V + k / l * kon * 1.5, [tuple(f) if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]).dot(V[list(f)].mean(0) - c) > 0 else tuple(f)[::-1] for f in F], 4, kop, 1)

    def kivilcim(s, p, d, boy, en, kop=.3, ton=0, kon=.012):
        """uçan kıvılcım: iki ucu sivri baklava çubuk"""
        p = np.asarray(p, float); d = birim(d); s.ark(np.array([p - d * boy * .5, p + d * boy * .12, p + d * boy * .5]), [.004, en, .004], kop, oz=.62, kon=.35, enaz=kon, kat=2, nab=0, ton=ton, kt=2)


def tas(r, boy, yas=.6):
    """kırık taş / cam parçası: bozulmuş sekiz yüzlü"""
    V = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float) * boy * r.uniform(.55, 1.15, (6, 1)) * [1, r.uniform(.6, 1), yas] + r.normal(0, boy * .12, (6, 3))
    return V, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]


def dondur(V, ek, a):
    ek = birim(V3(*ek)); c, s = math.cos(a), math.sin(a); V = np.asarray(V, float); return V * c + np.cross(ek, V) * s + np.outer(V @ ek, ek) * (1 - c)


# ------------------------------------------------------------------ çıkış
class Teknik:
    def __init__(s, kid):
        s.kid = kid; s.p = {}; s.obs = []; s.npz = {}; bpy.ops.wm.read_factory_settings(use_empty=True)

    def parca(s, ad, zaman, sure, ciz, renk, dongu=False, nabiz=(0, 0, 0, 0), yol_boy=None, yirt_bas=.999):
        """zaman = her karenin başladığı an (adım adım, tutulan kareler); ciz(ag, i, t); renk = 5 hex: öz, bant, koyu bant, gölge, kontur; nabiz = (sayı, hız, boy, ton)"""
        tr = []
        ham = []
        for i, t in enumerate(zaman):
            a = Ag(); ciz(a, i, t); ham.append((np.vstack(a.V), np.vstack(a.C).astype(np.float32), np.vstack(a.U), a.F))
        # KURAL 2026-12-22 (CLAUDE.md 27): her şey 60 kare/sn. Yazarın anahtar kareleri arası 1/60 sn ara karelerle dolar:
        # aynı topolojide konum / renk / uv doğrusal karışır, topoloji değişiyorsa kare tutulur. Döngüde son kare ilk kareye akar.
        kar, zaman2 = [], []
        for i, t in enumerate(zaman):
            kar.append(ham[i]); zaman2.append(float(t))
            t1 = float(zaman[i + 1]) if i + 1 < len(zaman) else (float(sure) if dongu else None)
            if len(zaman) == 1: t1 = None   # tek kareli duragan parca: kopyalamanin anlami yok (hareket yok)
            j = (i + 1) % len(zaman)
            if t1 is None or (i + 1 == len(zaman) and not dongu): continue
            A_, B_ = ham[i], ham[j]
            n = int(np.ceil((t1 - float(t)) * 60 - 1e-6))   # yukari yuvarla: hicbir aralik 1/60 sn'yi asmaz
            ayni = len(A_[0]) == len(B_[0]) and A_[3] == B_[3]
            for k in range(1, n):
                f = k / n
                if not ayni:                                     # topoloji değişiyor: aynı kareyi ara zamanda yeniden çiz (zamana bağlı büyüme akar)
                    a = Ag(); ciz(a, i, float(t) + (t1 - float(t)) * f)
                    if not a.V: a.ark(np.array([[0, 0, 0], [0, .004, 0]]), .001, kat=2, yan=3)   # bos ara kare: gorunmez kirinti (aralik acilmasin)
                    kar.append((np.vstack(a.V), np.vstack(a.C).astype(np.float32), np.vstack(a.U), a.F)); zaman2.append(float(t) + (t1 - float(t)) * f); continue
                kar.append((A_[0] + (B_[0] - A_[0]) * f, (A_[1] + (B_[1] - A_[1]) * f).astype(np.float32), A_[2] + (B_[2] - A_[2]) * f, A_[3])); zaman2.append(float(t) + (t1 - float(t)) * f)
        zaman = zaman2
        for i, t in enumerate(zaman):
            V, C, U, FF = kar[i]; nm = '%s_%03d' % (ad, i)
            me = bpy.data.meshes.new(nm); me.from_pydata(V.tolist(), [], FF); me.update(); q = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', C.ravel())
            li = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li); uv = me.uv_layers.new(name='V0'); uv.data.foreach_set('uv', U[li].astype(np.float32).ravel())
            o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); s.obs.append(o); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); tr.append(len(T) // 3)
            s.npz[nm + '/v'] = np.hstack([V[:, [0]], V[:, [2]], -V[:, [1]], U[:, :1], U[:, 1:], C]).astype(np.float32); s.npz[nm + '/i'] = T
        s.p[ad] = dict(kare=len(zaman), sure=sure, dongu=dongu, zaman=[round(float(t), 4) for t in zaman], katman=0, dil_boy=0., akis=0, yirt_bas=yirt_bas, madde=('ark' if (lambda h: .3 * int(h[0:2], 16) + .59 * int(h[2:4], 16) + .11 * int(h[4:6], 16))(renk[0]) / 255 > .86 else 'kati'), ucgen=max(tr), nabiz=list(nabiz), boya=list(nabiz),
                       **{k: ters(h) for k, h in zip(('c_beyaz', 'c_sari', 'c_turuncu', 'c_kizil', 'c_kor'), renk)}, renk=list(renk))
        if yol_boy: s.p[ad]['yol_boy'] = yol_boy
        return s

    def iz(s, ad, dallar, R, renk, kor_renk, n=512, kalin=.05, lekeler=(), kor_en=.42):
        """yerde kalan yanık: dal deseni (yol, kalınlık) + düz leke daireleri [(x, y, r, dis)]; keskin kenar, iki ton + kızgın öz"""
        y, x = np.mgrid[0:n, 0:n].astype(float); x = (x + .5) / n * 2 * R - R; y = (y + .5) / n * 2 * R - R; D = np.full((n, n), 9.)
        for q, w, *_ in dallar:
            for i in range(len(q) - 1):
                a, b = q[i], q[i + 1]; ra, rb = w[i] * kalin, w[i + 1] * kalin; pay = max(ra, rb) * 2.6 + .03
                i0, i1 = [int(np.clip((v + R) / (2 * R) * n, 0, n)) for v in (min(a[0], b[0]) - pay, max(a[0], b[0]) + pay)]; j0, j1 = [int(np.clip((v + R) / (2 * R) * n, 0, n)) for v in (min(a[1], b[1]) - pay, max(a[1], b[1]) + pay)]
                if i1 <= i0 or j1 <= j0: continue
                X, Y = x[j0:j1, i0:i1] - a[0], y[j0:j1, i0:i1] - a[1]; d = b - a; t = np.clip((X * d[0] + Y * d[1]) / (d @ d + 1e-9), 0, 1)
                D[j0:j1, i0:i1] = np.minimum(D[j0:j1, i0:i1], np.hypot(X - t * d[0], Y - t * d[1]) / np.maximum(.012, ra + (rb - ra) * t))
        for cx, cy, cr, dis in lekeler:
            g = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); kn = cr * (1 + .16 * np.sign(np.sin(a * dis)) * abs(np.sin(a * dis)) ** .5 + .10 * np.sin(a * (dis // 2 + 1) + cx * 9)); D = np.minimum(D, g / kn * 1.6)
        h = lambda q: np.array([(int(q[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]); al = (D < 1.9).astype(float); ic = (D < 1.0)[..., None]; rgb = np.where(ic, h(renk[1]), h(renk[0])); kr = (D < kor_en)[..., None] * h(kor_renk)
        for e, im in (('', np.concatenate([rgb ** (1 / 2.2), al[..., None]], -1)), ('_kor', np.concatenate([kr ** (1 / 2.2), np.ones((n, n, 1))], -1))):
            q = bpy.data.images.new(ad + e, n, n, alpha=True); q.pixels.foreach_set(im.astype(np.float32).ravel()); q.filepath_raw = '%s/%s_%s%s.png' % (GLB, s.kid, ad, e); q.file_format = 'PNG'; q.save()

    def bitir(s):
        yol = '%s/%s.glb' % (GLB, s.kid); mt = bpy.data.materials.new('futon'); mt.use_nodes = True
        for o in s.obs: o.data.materials.append(mt); o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=yol, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_normals=False, export_tangents=False, export_morph=False)
        np.savez_compressed('%s/%s.npz' % (NPZ, s.kid), **s.npz); v = json.load(open(VERI, encoding='utf8')) if os.path.exists(VERI) else {}; v[s.kid] = s.p
        json.dump(v, open(VERI, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
        print('CIKTI %s: %s | %.2f MB' % (s.kid, ', '.join('%s %dk %d ucgen' % (a, q['kare'], q['ucgen']) for a, q in s.p.items()), os.path.getsize(yol) / 1e6), flush=True)


def calistir(g):
    a = [k for x in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) for k in x.split(',')]
    for ad, fn in list(g.items()):
        if ad.startswith('j_') and (not a or ad[2:] in a): fn()
