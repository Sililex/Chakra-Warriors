"""Katon: Gōkakyū no Jutsu - alev gövdeleri (birim: topun yarıçapı = 1; ileri = +Y, yukarı = +Z).
Kaynak: refs/katon/goukakyuu (Itachi-Sasuke çarpışması, Obito'nun nefesi, Kakashi'nin derzli topu, Naruto'nun tuttuğu kuyruklu top).
  top    : 20 karelik tam döngü (1 sn) - sıcak kabarık baş, yüzeyi yalayıp arkada kopan kıvrık diller
  nefes  : ağızdan ince kama, ileride kabaran gövde, sonunda ağızdan kopup topa koşar (0.75 sn)
  patlama: yassı ışık -> dört yana kıvrılan diller + kabaran taç -> yırtılıp sönen kızıl parçalar (1.55 sn)
  kalan  : yerde kalan küçük alev, 12 karelik tam döngü (0.8 sn)
blender -b --python gokakyu.py -- [top nefes patlama kalan]"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alev_akisi as A

KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CIK = os.path.join(KOK, 'godot', 'assets', 'fx_bl', 'katon')
os.makedirs(CIK, exist_ok=True)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HEP = argv or ['top', 'nefes', 'patlama', 'kalan', 'kor']
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def izle(p0, v0, hiz, dt, n):
    """parçacıkları yürüt: yol[n+1, N, 3], hız[n+1, N, 3]"""
    P = [p0.copy()]; V = [v0.copy()]
    p, v = p0.copy(), v0.copy()
    for i in range(n):
        v = hiz(p, v, i * dt)
        p = p + v * dt
        P.append(p.copy()); V.append(v.copy())
    return np.array(P), np.array(V)


def top():
    T, N, dt = 1.0, 16, 1 / 120.
    rs = np.random.RandomState(7)
    # 1) yüzey topakları: burunda doğar, yüzeyi yalayıp arkaya kayar  2) diller: yan/üst/arkadan kopup kıvrılarak geride kalır
    def akis(p, v, t):
        r = np.linalg.norm(p, axis=1)[:, None] + 1e-6
        n = p / r
        u = np.array([0, -1.0, 0.0])                     # geriye esen hava
        q = np.clip(0.93 / r, 0, 1) ** 3
        w = u * (1 + q / 2) - 1.5 * q * n * (n @ u)[:, None]  # kürenin çevresinden akış
        w = w * 2.2
        w += np.stack([-p[:, 2], 0 * r[:, 0], p[:, 0]], 1) * 0.9 * np.exp(-((r - 1) / .5) ** 2)   # burgu (Itachi'nin sarmal kenarı)
        w += A.curl(p * 1.0, 2.6, 3) * (0.35 + 0.9 * ss(-0.2, -1.6, p[:, 1]))[:, None]
        w[:, 2] += 0.5 * ss(0.2, -1.5, p[:, 1])           # kuyruk yükselir
        cek = np.stack([-p[:, 0], 0 * p[:, 0], -p[:, 2]], 1) * (0.75 * ss(-0.9, -2.6, p[:, 1]))[:, None]   # kuyruk toplanır
        w += cek
        w += n * ((0.95 - r) * 6.0 * (r < 0.95))          # gövdenin içine girmez
        return w
    M1, M2 = 60, 46
    i = np.arange(M1); y = 0.95 - 1.5 * (i + .5) / M1; a = i * 2.39996
    q = np.sqrt(np.clip(1 - y * y, 0, 1)); p1 = np.stack([np.cos(a) * q, y, np.sin(a) * q], 1) * 0.9
    j = np.arange(M2); y = 0.45 - 1.25 * rs.rand(M2); a = j * 2.39996 + rs.rand(M2)
    q = np.sqrt(np.clip(1 - y * y, 0, 1)); p2 = np.stack([np.cos(a) * q, y, np.sin(a) * q], 1) * 0.92
    p0 = np.concatenate([p1, p2]); M = len(p0)
    L = np.concatenate([np.full(M1, 0.62), 0.62 + 0.36 * rs.rand(M2)])
    R = np.concatenate([0.17 + 0.07 * rs.rand(M1), 0.13 + 0.09 * rs.rand(M2)])
    ph = (np.arange(M) * 0.61803) % 1.0 * T
    sd = rs.rand(M)
    X, V = izle(p0, np.zeros_like(p0), akis, dt, 130)
    obs = []
    for f in range(N):
        t = f * T / N
        al = A.Alan((-1.7, -3.3, -1.6), (1.7, 1.2, 1.95), 0.05, 0.034)
        # çekirdek baş: hafif nefes alan, önü basık üç iç içe topak
        for c, r in (((0, .06, 0), .88), ((0, -.22, .03), .8), ((0, -.62, .08), .6)):
            al.damga(np.array(c), r, 0.86 if r > .85 else .66, .5, (0, -.3, 0))
        for j in range(26):                                    # kıvrılarak incelen kuyruk gövdesi
            w = j / 25.; y = -.5 - 2.0 * w; fa = 2 * np.pi * (t / T + w * 1.1)
            al.damga(np.array([.16 * w * np.sin(fa), y, .10 + .30 * w ** 1.5 + .13 * w * np.cos(fa)]), .66 * (1 - w) ** .8 + .02, .80 - .42 * w, .5, (0, -1.6, .2))
        for m in range(M):
            age = (t - ph[m]) % T
            if age > L[m]: continue
            u = age / L[m]; lick = m >= M1
            zarf = np.sin(np.pi * min(u * 1.6, .5 + max(0, u - .3125) * .727)) if lick else np.sin(np.pi * u)
            iz = 0.30 if lick else 0.10                    # geçmiş uzunluğu (sn): dil sivri kuyruk bırakır
            ns = 14 if lick else 4
            for s in range(ns):
                w = s / (ns - 1.0)
                g = age - w * iz * min(1, age / iz + .15)
                if g < 0: break
                # dilin UCU geride (hava geri eser): en eski parçacık gövdeye yakın; baş = kopan uç -> baş ince, kök kalın
                rr = R[m] * zarf * ((0.16 + 0.84 * w ** .8) if lick else 1 - .3 * w)
                if rr < 0.02: continue
                k = g / dt; k0 = int(k); x = X[k0, m] + (X[k0 + 1, m] - X[k0, m]) * (k - k0); v = V[k0, m]
                d = -x[1]
                heat = (1.08 - .40 * ss(-.6, 1.0, d) - .5 * ss(.9, 2.7, d)) - (0.14 * (1 - w) if lick else 0)
                al.damga(x, rr, heat, sd[m], v)
        def dil(P, e, t=t):
            # kök: dil boyunca geriye (-y) ve biraz yukarı yatar; sarmal eksen çevresinde
            q = P + np.stack([0 * e, 1.5 * e, -.4 * e], 1)
            a = q[:, 1] * .55; c, s_ = np.cos(a), np.sin(a)
            x, z = q[:, 0] * c - q[:, 2] * s_, q[:, 0] * s_ + q[:, 2] * c
            n1 = A.gurultu(np.stack([x * 2.7, z * 2.7, q[:, 1] * 1.25 + t * 3 / T], 1), 3, 1)
            n2 = A.gurultu(np.stack([x * 5.6, z * 5.6, q[:, 1] * 2.6 + t * 6 / T], 1), 6, 2)
            arka = ss(.95, -.5, q[:, 1])                  # burun düzgün, yanlardan geriye dil dil
            return (.62 * A.sivri(n1, .42, .86) + .17 * A.sivri(n2, .42, .86)) * (.10 + .95 * arka) - .03
        y_ = al.yuzey(dil=dil, sogu=.80, adapt=.3)
        obs.append(A.nesne('top_%02d' % f, y_, .9))
    return obs


def nefes():
    S, N, dt = 0.75, 18, 1 / 240.
    rs = np.random.RandomState(11)
    M = 150; t0 = np.sort(rs.rand(M)) * 0.46
    a = rs.rand(M) * 6.283; ac = 0.30 * np.sqrt(rs.rand(M))
    hz = 5.2 + 3.0 * rs.rand(M)
    v0 = np.stack([np.cos(a) * np.sin(ac), np.cos(ac), np.sin(a) * np.sin(ac)], 1) * hz[:, None]
    def akis(p, v, t):
        sp = np.linalg.norm(p, axis=1)
        v = v * (1 - 1.3 * dt)
        return v + (A.curl(p, 3.2, 5) * 9.0 * ss(.4, 2.2, sp)[:, None] + np.array([0, 0, 1.2])) * dt
    X, V = izle(np.zeros((M, 3)), v0, akis, dt, 190)
    L = 0.26 + 0.2 * rs.rand(M); sd = rs.rand(M)
    obs = []
    for f in range(N):
        t = (f + .6) * S / N
        al = A.Alan((-1.35, -.1, -1.2), (1.35, 4.3, 1.5), 0.036, 0.022)
        for m in range(M):
            age = t - t0[m]
            if age < 0 or age > L[m]: continue
            u = age / L[m]
            for s in range(12):
                w = s / 11.; g = age - w * 0.1
                if g < 0: break
                k = g / dt; k0 = int(k); x = X[k0, m] + (X[k0 + 1, m] - X[k0, m]) * (k - k0)
                if x[1] > .95 + t + 13.2 * max(0, t - .22) ** 2 - .8: continue   # topun içinde kalır, önüne geçmez
                d = np.linalg.norm(x)
                rr = (0.022 + 0.115 * d ** .95) * (1 - .75 * w) * (1 - ss(.55, 1, u)) * (.75 + .5 * sd[m])
                if rr < .016: continue
                al.damga(x, rr, 1.05 - .22 * d * .5 - .55 * ss(.35, 1, u), sd[m], V[k0, m])
        def dil(P, e, t=t):
            q = P + np.stack([0 * e, -1.4 * e, -.2 * e], 1); g = .25 + .3 * np.abs(q[:, 1])
            n = A.gurultu(np.stack([q[:, 0] / g * 1.6, q[:, 2] / g * 1.6, q[:, 1] * 2.0 - t * 9], 1), 0, 5)
            return .55 * g * np.clip(n - .5, 0, 1) * 1.8 - .01
        y_ = al.yuzey(dil=dil, sogu=.8, adapt=.12)
        if y_: obs.append(A.nesne('nefes_%02d' % f, y_, .5))
    return obs


def patlama():
    """tek gövde: yerden yelpaze gibi açılan kubbe + yerde koşan etek; diller merkezden dışa ve yukarı yatar, sönerken lif lif yırtılıp yükselir"""
    S, N, dt = 1.55, 34, 1 / 240.
    ZM = -1.0
    rs = np.random.RandomState(23)
    M = 30; ga = 2.39996; i = np.arange(M)
    d0 = np.stack([np.cos(i * ga), np.sin(i * ga), -.15 + 1.5 * rs.rand(M)], 1); d0 /= np.linalg.norm(d0, axis=1)[:, None]
    def akis(p, v, t):                                         # kancalar: çarpışma karesindeki uzun kıvrık diller
        v = v * (1 - 3.4 * dt) + (A.curl(p, 1.5, 9) * 30. * ss(.03, .25, t) + np.array([0, 0, 2.5])) * dt
        alt = p[:, 2] < ZM + .15; v[alt, 2] = np.abs(v[alt, 2]) * .3
        return v
    X, V = izle(d0 * .7, d0 * (8.5 + 4 * rs.rand(M))[:, None], akis, dt, 400)
    R = .10 + .09 * rs.rand(M); t0 = .08 * rs.rand(M); L = .55 + .4 * rs.rand(M); sd = rs.rand(M)
    orta = np.array([0, 0, ZM - .1])
    obs = []
    for f in range(N):
        t = (f / (N - 1.)) ** 1.25 * S * .97 + .012
        al = A.Alan((-3.3, -3.3, ZM - .15), (3.3, 3.3, 3.3), 0.09, 0.055); al.pay = 1.0
        P = al.izgara()
        e1 = 1 - np.exp(-t * 11); e2 = 1 - np.exp(-t * 3.2)
        r = .95 + .62 * e1 + .18 * e2; cz = .25 * e1 + .75 * e2 * ss(.1, 1.2, t)         # kubbe dolar, sonra yükselir
        kub = r - np.sqrt(P[..., 0] ** 2 + P[..., 1] ** 2 + ((P[..., 2] - cz) / (1.0 + .18 * e2)) ** 2)
        bel = np.hypot(P[..., 0], P[..., 1])
        er = .6 + 1.75 * (1 - np.exp(-t * 6.5)); ez = .42 * (1 - .75 * ss(.1, .8, t))     # yerde koşan etek
        ete = ez - np.sqrt(np.maximum(0, np.abs(bel - er * .72) - er * .28) ** 2 + (P[..., 2] - ZM - .1) ** 2)
        g = .12 * np.logaddexp(kub / .12, ete / .12)
        if t > .2: g = np.minimum(g, .42)                      # yırtılınca dolu kaya değil lifler kalsın
        d = P - orta; rr = np.linalg.norm(d, axis=-1) + 1e-6; d = d / rr[..., None]
        al.S[:] = np.exp(np.clip(g / al.k, -26, 40))
        vel = d * (6.5 * np.exp(-t * 7) + .7) + np.array([0, 0, .9 * ss(.15, .6, t)])
        heat = 1.22 - .30 * ss(.2, 1.0, t) - .30 * ss(.9, 1.5, t) - .13 * np.clip(rr - .8, 0, 3)
        al.A[..., 0] = al.S * heat; al.A[..., 1:3] = (al.S * .5)[..., None]; al.A[..., 3:6] = al.S[..., None] * vel
        for m in range(M):
            age = t - t0[m]
            if age < 0 or age > L[m]: continue
            u = age / L[m]
            for j in range(14):
                w = j / 13.; q = age - w * .24
                if q < 0: break
                k0 = min(int(q / dt), 399)
                rk = R[m] * (1 - ss(.4, 1, u)) * (w / .4 if w < .4 else 1 - .8 * (w - .4) / .6) * (.5 + .5 * ss(0, .2, u)) + .02
                al.damga(X[k0, m], rk, 1.0 - .5 * u, sd[m], V[k0, m])
        ye = 1.05 * ss(.28, 1.55, t) ** 1.25; ust = .55 * ss(.15, .9, t)
        def dil(P, e, t=t):
            d = P - orta; d = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
            yan = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
            q = P - (d * (1.0 - ust) + yan * .5 + np.array([0, 0, .25 + ust])) * e[:, None]   # kök: diller dışa + burgulu + yukarı
            d = q - orta; r = np.linalg.norm(d, axis=1)[:, None] + 1e-6; d = d / r
            ak = 2.6 * (1 - np.exp(-3.0 * t)) + .9 * t
            n1 = A.gurultu(d * 4.6 + d * (r * .55 - ak) + 20, 0, 3)
            n2 = A.gurultu(d * 10. + d * (r * 1.5 - ak * 2.) + 40, 0, 4)
            return (1.05 * A.sivri(n1, .40, .84) + .26 * A.sivri(n2, .40, .86)) * (.35 + .65 * ss(0, .12, t)) - .05 - ye * (1.25 - .95 * (n1 * .7 + n2 * .3))
        y_ = al.yuzey(zemin=ZM, dil=dil, sogu=.50, adapt=.35)
        if y_: obs.append(A.nesne('patlama_%02d' % f, y_, .9))
    return obs


def kalan():
    T, N, dt = .8, 12, 1 / 120.
    rs = np.random.RandomState(31)
    M = 26; a = np.arange(M) * 2.39996; q = .62 * np.sqrt((np.arange(M) + .5) / M)
    p0 = np.stack([np.cos(a) * q, np.sin(a) * q, np.zeros(M)], 1)
    def akis(p, v, t):
        w = np.stack([-p[:, 0] * .9, -p[:, 1] * .9, 1.75 + 0 * p[:, 0]], 1)
        return w + A.curl(p, 3.0, 4) * .65 * ss(.1, .8, p[:, 2])[:, None]
    X, V = izle(p0, np.zeros_like(p0), akis, dt, 130)
    L = .5 + .28 * rs.rand(M) * (1.2 - q / .62); ph = (np.arange(M) * .61803) % 1 * T; sd = rs.rand(M)
    R = .17 * (1.25 - .7 * q / .62)
    obs = []
    for f in range(N):
        t = f * T / N
        al = A.Alan((-1., -1., -.1), (1., 1., 1.75), .042, .04)
        for m in range(M):
            al.damga(p0[m], R[m] * .6, .95, sd[m], (0, 0, 0))
            age = (t - ph[m]) % T
            if age > L[m]: continue
            u = age / L[m]
            for s in range(10):
                w = s / 9.; g = age - w * .26
                if g < 0: break
                k = g / dt; k0 = int(k); x = X[k0, m] + (X[k0 + 1, m] - X[k0, m]) * (k - k0)
                rr = R[m] * np.sin(np.pi * min(1, u * .8 + .2)) * (.12 + .88 * w)
                if rr < .02: continue
                al.damga(x, rr, 1.0 - .55 * ss(.1, 1.25, x[2]), sd[m], V[k0, m])
        def dil(P, e, t=t):
            q = P - np.stack([0 * e, 0 * e, 1.3 * e], 1)
            n = A.gurultu(np.stack([q[:, 0] * 5, q[:, 1] * 5, q[:, 2] * 2.4 - t * 4 / T], 1), 4, 6)
            return .42 * np.clip(n - .45, 0, 1) * 1.5 - .01
        y_ = al.yuzey(zemin=-.03, dil=dil, sogu=.8, adapt=.12)
        obs.append(A.nesne('kalan_%02d' % f, y_, .25))
    return obs


def kor():
    """savrulan kıvılcım: iki ucu sivri, kıvrık ince pul (birim boy 1, uzun yönü yukarı)"""
    import bpy
    V, F = [], []
    n = 5
    for i in range(n + 1):
        u = i / n; g = .13 * np.sin(np.pi * u) ** .8; b = .16 * np.sin(np.pi * u)
        for k in range(3):
            a = k * 2.0944; V.append((b + g * np.cos(a), g * np.sin(a), u - .5))
    for i in range(n):
        for k in range(3):
            a, c = i * 3 + k, i * 3 + (k + 1) % 3; F.append((a, c, c + 3, a + 3))
    me = bpy.data.meshes.new('kor'); me.from_pydata(V, [], F); me.update()
    ob = bpy.data.objects.new('kor', me); bpy.context.scene.collection.objects.link(ob)
    return [ob]


def yanik():
    """yerde kalan kavruk iz: kömür orta, dışa savrulan fırça çizgileri (RGBA) + kor çatlakları (ayrı resim)"""
    import bpy
    n = 512; y, x = np.mgrid[0:n, 0:n] / (n / 2.) - 1 + 1e-4
    r = np.hypot(x, y); a = np.arctan2(y, x); c, s_ = np.cos(a), np.sin(a)
    isin = A.gurultu(np.stack([c * 5, s_ * 5, r * 1.2], -1), 0, 8) * .6 + A.gurultu(np.stack([c * 13, s_ * 13, r * 2.5], -1), 0, 9) * .4
    leke = A.gurultu(np.stack([x * 5, y * 5, 0 * x], -1), 0, 10) * .6 + A.gurultu(np.stack([x * 12, y * 12, 0 * x], -1), 0, 12) * .4
    al = ss(.0, .22, (.52 + .9 * (isin - .42)) - r) * (.78 + .22 * ss(.35, .5, leke))
    k1 = np.abs(A.gurultu(np.stack([x * 6 + leke, y * 6, 0 * x + 3], -1), 0, 14) - .5)
    kor = (1 - ss(.0, .045, k1)) * ss(.62, .25, r) * ss(.3, .55, leke)
    ton = np.where(leke > .52, 1., .62)[..., None]
    rgb = np.array([.055, .038, .032]) * ton
    def yaz(ad, im):
        g = bpy.data.images.new(ad, n, n, alpha=True); g.pixels.foreach_set(im.astype(np.float32).ravel())
        g.filepath_raw = os.path.join(CIK, ad + '.png'); g.file_format = 'PNG'; g.save()
    yaz('gokakyu_yanik', np.concatenate([rgb, al[..., None]], -1))
    yaz('gokakyu_yanik_kor', np.concatenate([kor[..., None] * np.array([1., .34, .04]), 0 * r[..., None] + 1], -1))
    return []


for ad in HEP:
    A.bosalt()
    obs = globals()[ad]()
    if not obs: continue
    vs = [len(o.data.vertices) for o in obs]
    tr = [A.ucgen(o) for o in obs]
    yol = os.path.join(CIK, 'gokakyu_%s.glb' % ad)
    A.disa(yol, obs)
    print('CIKTI %s kare %d kose ort %d max %d ucgen max %d boy %.1f MB' % (ad, len(obs), np.mean(vs), max(vs), max(tr), os.path.getsize(yol) / 1e6))
