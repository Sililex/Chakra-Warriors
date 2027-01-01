"""Katon alev gövdesi üreteci (Blender içinde numpy + OpenVDB).
Alev parçacıkları (konum, yarıçap, ısı, hız geçmişi) -> her kare tek parça kapalı alev yüzeyi.
Köşede: renk = (ısı, çukur, kalınlık, tohum), UV0/UV1 = (hız xyz, boş) : oyun iki kare arasını hızla 60 FPS'te akıtır.
Burada yalnız araç var; her tekniğin biçimi, akışı ve ritmi kendi betiğindedir."""
import bpy, numpy as np, pyopenvdb as vdb


def curl(p, s, seed):
    """bölünmesiz kıvrım alanı (üç sinüs potansiyelinden): diller birbirine dolanır, yoktan şişmez"""
    r = np.random.RandomState(seed)
    out = np.zeros_like(p)
    for o in range(3):
        K = r.normal(size=(3, 3)) * s * (1.0 + o * 0.7)
        ph = r.uniform(0, 6.28, 3)
        a = 1.0 / (1.0 + o * 0.8)
        for c in range(3):
            g = np.cos(p @ K[c] + ph[c])[:, None] * K[c] * a / s   # grad(sin(k.p))
            e = np.zeros(3); e[c] = 1.0
            out += np.cross(g, e)
    return out * 0.45


def gurultu(q, per=0, seed=0):
    """0..1 değer gürültüsü; per>0 ise 3. eksende o tamsayı uzunlukta tekrar eder (döngü dikişsiz kapanır)"""
    i = np.floor(q).astype(np.int64); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10)
    tab = np.random.RandomState(seed).rand(4096)
    r = 0.0
    for c in range(8):
        a, b, d = c & 1, (c >> 1) & 1, (c >> 2) & 1
        z = i[..., 2] + d
        if per: z = np.mod(z, per)
        h = tab[((i[..., 0] + a) * 73 + (i[..., 1] + b) * 179 + z * 283 + ((i[..., 0] + a) * (i[..., 1] + b) % 61) * 37) & 4095]
        r = r + h * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(d, f[..., 2], 1 - f[..., 2])
    return r


def sivri(n, alt, ust):
    """gürültü tepesini sivri uca çevirir: tepeden uzaklık doğrusal düşer (yuvarlak yumru değil alev ucu)"""
    return 1 - np.sqrt(np.clip((ust - n) / (ust - alt), 0, 1))


class Alan:
    pay = 0.6          # yüzeyin dışında alev dillerine ayrılan uzaklık

    def __init__(s, lo, hi, h, k):
        s.lo = np.array(lo, float); s.h = h; s.k = k
        s.n = np.ceil((np.array(hi, float) - s.lo) / h).astype(int) + 1
        s.S = np.full(s.n, 1e-12, np.float64)
        s.A = np.zeros(tuple(s.n) + (8,), np.float32)   # ısı, kalınlık, tohum, hız, omurga yeri

    def damga(s, p, r, heat, seed, v, om=0.0, sert=0.0):
        if sert > .9: heat = 1.15 if heat > 1.25 else heat * .46     # yüz: turuncu et, yalnız göz / diş / gırtlak kor
        k = s.k; R = r + max(4.5 * k, s.pay)
        a = np.maximum(np.floor((p - R - s.lo) / s.h).astype(int), 0)
        b = np.minimum(np.ceil((p + R - s.lo) / s.h).astype(int) + 1, s.n)
        if (b <= a).any(): return
        ax = [(np.arange(a[i], b[i]) * s.h + s.lo[i] - p[i]) for i in range(3)]
        d = np.sqrt(ax[0][:, None, None] ** 2 + ax[1][None, :, None] ** 2 + ax[2][None, None, :] ** 2)
        w = np.exp(np.clip((r - d) / k, -26, 40))
        w[d > R] = 0
        sl = tuple(slice(a[i], b[i]) for i in range(3))
        s.S[sl] += w
        at = np.array([heat, r, seed, v[0], v[1], v[2], om, sert], np.float32)
        s.A[sl] += (w[..., None] * at).astype(np.float32)

    def murekkep(s, pts, w, yapis=.45):
        """yüzeye fırça çizgisi: pts[n,3] (yüzeye oturtulur), w = yarı kalınlık (m). Köşe rengi A = çizgiye uzaklık; kenar ağ sıklığından bağımsız keskin"""
        if not hasattr(s, 'mr'): s.mr = []
        pts = np.asarray(pts, float); s.mr.append((pts, np.broadcast_to(w, (len(pts),)).astype(float), yapis))

    def _murekkep(s, P):
        from mathutils.kdtree import KDTree
        kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); Q = []; W = []
        for pts, w, yap in s.mr:
            for tur in range(2):
                o = []
                for p in pts: c, _, d = kd.find(p); o.append(np.array(c) if d < yap else p)
                pts = np.array(o)
                if tur == 0 and len(pts) > 4: pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
            if L[-1] < 1e-6: Q.append(pts[:1]); W.append(w[:1]); continue
            n = max(2, int(L[-1] / max(.35 * s.h, .5 * w.mean()))); u = np.linspace(0, L[-1], n); Q.append(np.stack([np.interp(u, L, pts[:, i]) for i in range(3)], 1)); W.append(np.interp(u, L, w))
        Q = np.vstack(Q); W = np.hstack(W); e = np.full(len(P), 9.)
        for i in range(0, len(Q), 256): e = np.minimum(e, (np.linalg.norm(P[:, None] - Q[None, i:i + 256], axis=2) - W[None, i:i + 256]).min(1))
        return np.clip(.5 - e / (5. * s.h), 0, 1)

    def izgara(s):
        ax = [np.arange(s.n[i]) * s.h + s.lo[i] for i in range(3)]
        return np.stack(np.meshgrid(*ax, indexing='ij'), -1)

    def yuzey(s, zemin=None, adapt=0.0, dil=None, sogu=0.0):
        """dil(P, e) -> yüzeyden dışarı alev dili boyu (e: yüzeye uzaklık; kök e kadar geriden alınırsa dil yatar)"""
        f = s.k * np.log(s.S)
        if dil is not None:
            P = s.izgara(); m = f > -s.pay * 1.02
            e = np.maximum(0, -f[m])
            f[m] = f[m] + dil(P[m], e)
            s.A[m, 0] -= (s.S[m] * sogu * e).astype(np.float32)   # dil ucu soğuk
        f = np.maximum(f, -3 * s.h)
        f = np.minimum(f, 8 * s.h)
        if zemin is not None:
            z = np.arange(s.n[2]) * s.h + s.lo[2]
            f = np.minimum(f, (z - zemin)[None, None, :])
        for ax in range(3):   # ızgara kenarı hep dışarıda
            sl = [slice(None)] * 3
            for e in (0, -1):
                sl[ax] = e; f[tuple(sl)] = -3 * s.h
        g = vdb.FloatGrid(background=float(3 * s.h))
        g.copyFromArray((-f).astype(np.float32))
        pts, tris, quads = g.convertToPolygons(0.0, adapt)
        if len(pts) == 0: return None
        # yumuşatılmış alan: büyük biçimin normali + çukur (topaklar arası derz)
        def bul(x, n):
            for _ in range(n):
                for ax in range(3):
                    x = (np.roll(x, 1, ax) + x * 2 + np.roll(x, -1, ax)) * 0.25
            return x
        b1 = bul(f, 2); b2 = bul(f, 12)
        G = np.stack(np.gradient(-b1), -1)
        def orn(F):
            q = np.clip(pts, 0, np.array(s.n) - 1.001); i = q.astype(int); t = q - i
            r = 0
            for c in range(8):
                o = np.array([(c >> a) & 1 for a in range(3)])
                w = np.prod(np.where(o, t, 1 - t), 1)
                v = F[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]]
                r = r + (v * (w[:, None] if v.ndim > 1 else w))
            return r
        n = orn(G); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        at = orn(s.A) / (orn(s.S.astype(np.float64))[:, None] + 1e-9)
        cuk = np.clip(orn(b2) / (2.2 * s.h) + 0.5, 0, 1)   # 1 = derin çukur, 0 = sivri uç / tepe
        P = pts * s.h + s.lo
        if hasattr(s, 'mr'): at[:, 7] = np.maximum(at[:, 7], s._murekkep(P))
        if hasattr(s, 'mbolge'): at[:, 7] = np.maximum(at[:, 7], np.clip(.5 - s.mbolge(P) / (5. * s.h), 0, 1) * (at[:, 0] < 1.3))
        faces = [tuple(int(x) for x in q[::-1]) for q in quads] + [tuple(int(x) for x in q[::-1]) for q in tris]
        return P, n, at, cuk, faces


def nesne(ad, y, rmax):
    P, n, at, cuk, faces = y
    me = bpy.data.meshes.new(ad)
    me.from_pydata([tuple(p) for p in P], [], faces)
    # yüz yönü denetimi: normal alanla ters düşüyorsa çevir
    me.update()
    fn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3)
    fv = np.array([p.vertices[0] for p in me.polygons])
    if (fn * n[fv]).sum() < 0: me.flip_normals()
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    C = np.stack([np.clip(at[:, 0], 0, 1), cuk, np.clip(at[:, 1] / rmax, 0, 1), np.clip(at[:, 7], 0, 1)], 1).astype(np.float32)
    ca.data.foreach_set('color', C.ravel())
    li = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li)
    V = at[:, 3:6]
    for nm, uv in (('V0', V[:, :2]), ('V1', np.stack([V[:, 2], at[:, 6]], 1))):
        l = me.uv_layers.new(name=nm)
        l.data.foreach_set('uv', uv[li].astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.normals_split_custom_set_from_vertices([tuple(x) for x in n])
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def ucgen(ob):
    import bmesh
    n = [tuple(v.normal) for v in ob.data.vertices]
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def disa(yol, obs):
    mt = bpy.data.materials.get('alev') or bpy.data.materials.new('alev')
    mt.use_nodes = True
    for o in obs:
        if not o.data.materials: o.data.materials.append(mt)
    for o in bpy.data.objects: o.select_set(o in obs)
    bpy.ops.export_scene.gltf(filepath=yol, export_format='GLB', use_selection=True, export_yup=True, export_animations=False,
        export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_normals=True, export_tangents=False, export_morph=False)


def bosalt():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- tekniklerin ortak üretim hattı (yalnız araç)
import os, json
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CIK = os.path.join(KOK, 'godot', 'assets', 'fx_bl', 'katon')
VERI = os.path.join(KOK, 'godot', 'data', 'katon_alev.json')
ONZ = os.path.join(KOK, '_tmp', 'katon', 'npz')
ss = lambda a, b, x: np.clip((np.asarray(x, float) - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
GA = 2.399963


def izle(p0, v0, hiz, dt, n):
    P = [p0.copy()]; V = [v0.copy()]; p, v = p0.copy(), v0.copy()
    for i in range(n):
        v = hiz(p, v, i * dt); p = p + v * dt
        P.append(p.copy()); V.append(v.copy())
    return np.array(P), np.array(V)


def yig(L, ek=0):
    """np.stack, ama tek sayı / dizi karışabilir"""
    return np.stack(np.broadcast_arrays(*L), ek)


def yol_damga(al, yol, r, isi, hiz=None, s0=0.0, s1=1.0, sd=.5, sert=0.0):
    """nokta dizisi boyunca kalınlığı değişen gövde: yol[n,3], r[n], isi[n]; omurga yeri s0..s1"""
    yol = np.asarray(yol, float); n = len(yol)
    r = np.broadcast_to(r, (n,)); isi = np.broadcast_to(isi, (n,))
    if hiz is None:
        hiz = np.gradient(yol, axis=0) if n > 1 else np.zeros((1, 3)); hiz = hiz / (np.linalg.norm(hiz, axis=1)[:, None] + 1e-6) * .3
    hiz = np.broadcast_to(hiz, (n, 3))
    if n > 1:                                        # ince kol boncuk boncuk kopmasın: aralık kalınlığa göre sıklaşır
        d = np.linalg.norm(np.diff(yol, axis=0), axis=1); rr = np.maximum((r[1:] + r[:-1]) / 2, .012); g = np.r_[0, np.cumsum(d / rr)]; m = int(g[-1] / .9) + 1
        if m > n * 1.3 and m < 1200:
            u = np.linspace(0, g[-1], m); ic = lambda a: np.stack([np.interp(u, g, a[:, i]) for i in range(a.shape[1])], 1); yol = ic(yol); hiz = ic(np.asarray(hiz)); sn = s0 + (s1 - s0) * np.interp(u, g, np.linspace(0, 1, n)); r = np.interp(u, g, r); isi = np.interp(u, g, isi)
            for i in range(m):
                if r[i] > .012: al.damga(yol[i], float(r[i]), float(isi[i]), sd, hiz[i], float(sn[i]), sert)
            return
    for i in range(n):
        if r[i] > .012: al.damga(yol[i], float(r[i]), float(isi[i]), sd, hiz[i], s0 + (s1 - s0) * i / max(1, n - 1), sert)


def egri(pts, n):
    """Catmull-Rom: az noktadan yumuşak yol"""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); m = len(p) - 3
    o = []
    for u in np.linspace(0, m - 1e-6, n):
        i = int(u); t = u - i; a, b, c, d = p[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)


class Teknik:
    """Bir jutsunun parçaları: her parça kare dizisi + boya ayarı. bitir() tek glb, oyun verisi ve önizleme verisi yazar."""
    def __init__(s, kid):
        s.kid = kid; s.p = {}; s.obs = []; bosalt()

    def parca(s, ad, N, sure, kutu, h, k, ciz, dongu=False, dil=None, sogu=.6, zemin=None, adapt=.3, pay=.6, us=1.0, rmax=.9, boya=None):
        kl = []; zam = []
        # KURAL 2026-12-22 (CLAUDE.md 27): her şey 60 kare/sn. Her kare kendi anında sıfırdan hesaplandığı için (şekil karadan kareye
        # değişir, karıştırılamaz) yazarın kareleri 1/60 sn ızgarasıyla birleşir: hiçbir aralık 1/60 sn'yi aşmaz.
        if dongu: tl = [f * sure / max(N, int(np.ceil(sure * 60 - 1e-6))) for f in range(max(N, int(np.ceil(sure * 60 - 1e-6))))]
        else:
            tl = [(f / (N - 1.)) ** us * sure * .97 + .5 * sure / N * .2 for f in range(N)]; son = tl[-1]
            iz = [round(tl[0] + i / 60., 4) for i in range(int(np.ceil((son - tl[0]) * 60 - 1e-6)) + 1)]   # 1/60 ızgarası (son kareyi de örter)
            tl = sorted(iz + [round(t, 4) for t in tl if min(abs(t - g) for g in iz) > .004])   # yazarın karesi ızgaraya çok yakınsa ızgara kalır
        for f, t in enumerate(tl):
            al = Alan(kutu[0], kutu[1], h, k); al.pay = pay
            ciz(al, t)
            d = (lambda P, e, t=t: dil(P, e, t)) if dil else None
            y = al.yuzey(zemin=zemin, dil=d, sogu=sogu, adapt=adapt)
            if y is None:
                if dongu: raise SystemExit('%s %s kare %d bos' % (s.kid, ad, f))
                continue
            o = nesne('%s_%02d' % (ad, len(kl)), y, rmax); kl.append(o); zam.append(round(float(t), 4))
        s.obs += kl
        s.p[ad] = dict(kare=len(kl), sure=sure, dongu=dongu, zaman=zam, katman=6, dil_boy=.2)
        s.p[ad].update(boya or {})
        return s

    def kor(s, en=.13, kiv=.16, n=5, uc=.8):
        """tekniğin kendi savrulan parçası: en = kalınlık, kiv = kıvrım, uc = sivrilik (birim boy 1, uzun yönü yukarı)"""
        V, F = [], []
        for i in range(n + 1):
            u = i / n; g = en * np.sin(np.pi * u) ** uc; b = kiv * np.sin(np.pi * u)
            for k in range(3): V.append((b + g * np.cos(k * 2.0944), g * np.sin(k * 2.0944), u - .5))
        for i in range(n):
            for k in range(3): a, c = i * 3 + k, i * 3 + (k + 1) % 3; F.append((a, c, c + 3, a + 3))
        me = bpy.data.meshes.new('kor_00'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('kor_00', me); bpy.context.scene.collection.objects.link(o); s.ek = getattr(s, 'ek', []) + [o]

    def iz(s, yan, kor=None, n=384, ton=(.055, .038, .032), ad='iz'):
        """yerde kalan iz: yan(x, y, r, a, g) -> 0..1 kavrukluk; kor(...) -> kızgın yerler; g(sıklık, tohum) = gürültü"""
        y, x = np.mgrid[0:n, 0:n] / (n / 2.) - 1 + 1e-4; r = np.hypot(x, y); a = np.arctan2(y, x)
        g = lambda f, sd, sx=1., sy=1.: gurultu(np.stack([x * f * sx, y * f * sy, 0 * x + sd], -1), 0, sd)
        kn = ss(1., .88, np.maximum(abs(x), abs(y))); al = np.clip(yan(x, y, r, a, g), 0, 1) * kn * (.75 + .25 * ss(.35, .5, g(9, 5)))
        t = np.where(g(7, 6) > .5, 1., .62)[..., None]; K = (np.clip(kor(x, y, r, a, g), 0, 1) if kor else 0 * r) * kn
        for e, im in (('', np.concatenate([np.array(ton) * t, al[..., None]], -1)), ('_kor', np.concatenate([K[..., None] * np.array([1., .34, .04]), 0 * r[..., None] + 1], -1))):
            q = bpy.data.images.new(ad + e, n, n, alpha=True); q.pixels.foreach_set(im.astype(np.float32).ravel()); q.filepath_raw = os.path.join(CIK, '%s_%s%s.png' % (s.kid, ad, e)); q.file_format = 'PNG'; q.save()

    def kati(s, ad, parcalar, aci=35):
        """alev olmayan katı parçalar (kil, çakmak...): [(V, F, C)] -> <ad>_00.. ; C = köşe rengi. Oyunda kendi boyalı malzemesiyle."""
        if not hasattr(s, 'ek'): s.ek = []
        s.kt = getattr(s, 'kt', {})
        for i, (V, F, C) in enumerate(parcalar):
            nm = '%s_%02d' % (ad, i); me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update(); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            ca.data.foreach_set('color', np.hstack([np.broadcast_to(C, (len(V), 3)), np.ones((len(V), 1))]).astype(np.float32).ravel()); me.set_sharp_from_angle(angle=np.radians(aci)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
            o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); s.ek.append(o); me.calc_loop_triangles(); w = []
            for t in me.loop_triangles:
                for k in range(3): v = me.vertices[t.vertices[k]].co; n = t.normal; w.append((v[0], v[2], -v[1], n[0], n[2], -n[1]))
            s.kt['#%s' % nm] = np.array(w, np.float32)

    def bitir(s):
        os.makedirs(CIK, exist_ok=True); os.makedirs(ONZ, exist_ok=True)
        yol = os.path.join(CIK, s.kid + '.glb'); disa(yol, s.obs + getattr(s, 'ek', []))
        D = {}
        for o in s.obs:
            me = o.data; me.calc_loop_triangles(); n = len(me.vertices); g = lambda a, at, k, d=np.float32: (lambda b: (a.foreach_get(at, b), b)[1])(np.empty(len(a) * k, d))
            co = g(me.vertices, 'co', 3).reshape(-1, 3); tri = g(me.loop_triangles, 'vertices', 3, np.int32)
            cn = np.zeros((n, 3), np.float32); li = g(me.loops, 'vertex_index', 1, np.int32)
            ln = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', ln); cn[li] = ln.reshape(-1, 3)
            col = g(me.color_attributes['Col'].data, 'color', 4).reshape(-1, 4)
            u0 = np.zeros((n, 2), np.float32); u0[li] = g(me.uv_layers['V0'].data, 'uv', 2).reshape(-1, 2)
            u1 = np.zeros((n, 2), np.float32); u1[li] = g(me.uv_layers['V1'].data, 'uv', 2).reshape(-1, 2)
            yz = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
            D[o.name + '/v'] = np.hstack([yz(co), yz(cn), u0[:, :1], 1 - u0[:, 1:], u1[:, :1], 1 - u1[:, 1:], col]).astype(np.float16 if 0 else np.float32)
            D[o.name + '/i'] = tri
        D.update(getattr(s, 'kt', {})); np.savez_compressed(os.path.join(ONZ, s.kid + '.npz'), **D)
        v = json.load(open(VERI, encoding='utf8')) if os.path.exists(VERI) else {}
        v[s.kid] = s.p
        json.dump(v, open(VERI, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
        __import__('json'); __import__('subprocess').run(['python', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'madde.py')], capture_output=True)      # yüzey: madde.py
        vs = [len(o.data.vertices) for o in s.obs or s.ek]
        print('CIKTI %s: %s | kose ort %d max %d | %.1f MB' % (s.kid, ', '.join('%s %d' % (a, q['kare']) for a, q in s.p.items()), np.mean(vs), max(vs), os.path.getsize(yol) / 1e6))


def yer_atesi(al, t, S, nok, boy, r, isi=.95, egik=(0, 0), genis=1.5):
    """yerde yanan kümeler (döngü): nok[n,2] dipler; boy, r = dizi ya da sayı; her dilin kendi evresi"""
    n = len(nok); boy = np.broadcast_to(boy, (n,)); r = np.broadcast_to(r, (n,))
    for i, (x, y) in enumerate(nok):
        f = 2 * np.pi * (t / S + (i * .618) % 1); b = boy[i] * (.72 + .34 * np.sin(f)); w = np.linspace(0, 1, 7)
        sal = .22 * b * w ** 1.5
        p = np.stack([x + sal * np.sin(f + w * 4) + egik[0] * b * w, y + sal * np.cos(f * 1 + w * 4 + i) + egik[1] * b * w, b * w], 1)
        yol_damga(al, p, r[i] * (1 - w) ** .8 * np.where(w < .1, genis, 1) + .02, isi - .55 * w, (0, 0, 1.5), sd=(i * .37) % 1)


def cizgi(al, pts, r0, r1, isi, sert=1.0, n=None, ayna=False, us=1.0, hiz=(0, 0, 0)):
    """iki ucu farklı kalınlıkta kıvrık parça (boynuz, diş, kaş...); ayna: x'te eşi de"""
    L = np.linalg.norm(np.diff(np.asarray(pts, float), axis=0), axis=1).sum(); n = n or max(4, int(L / max(.02, min(r0, max(r1, r0 * .4)) * .7)))
    y = egri(pts, n); w = np.linspace(0, 1, n) ** us; r = r0 + (r1 - r0) * w; q = isi if np.ndim(isi) == 0 else np.interp(w, np.linspace(0, 1, len(isi)), isi)
    for s in ((1, -1) if ayna else (1,)): yol_damga(al, y * [s, 1, 1], np.maximum(r, .0125), q, hiz, sert=sert)


def calistir(g):
    """blender -b --python grupN.py -- [id...] : adı verilen (ya da dosyadaki bütün) teknikleri üret"""
    import sys
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for ad, fn in [(k, v) for k, v in g.items() if k.startswith('j_')]:
        if not a or ad[2:] in a: fn()


def diller(amp, en, boy, yat, akis, eks=1, per=0, ince=.28, seed=1, burgu=0.0, maske=None, alt=.42, ust=.86):
    """sivri alev dilleri: en/boy = enine/boyuna sıklık (1/m), yat = dilin uzaklık başına kaydığı yön, akis = birim/sn (eks yönünde)
    per > 0: döngü süresince tam per desen kayar (akis = per/süre verilmeli)"""
    yat = np.array(yat, float); o = [i for i in range(3) if i != eks]
    def f(P, e, t):
        q = P - yat * e[:, None]; b = q[:, eks]; x, y = q[:, o[0]], q[:, o[1]]
        if burgu: c, s = np.cos(b * burgu), np.sin(b * burgu); x, y = x * c - y * s, x * s + y * c
        n1 = gurultu(np.stack([x * en, y * en, b * boy - akis * t], 1), per, seed)
        n2 = gurultu(np.stack([x * en * 2.1, y * en * 2.1, b * boy * 2 - akis * 2 * t], 1), per * 2, seed + 1)
        a = amp * sivri(n1, alt, ust) + amp * ince * sivri(n2, alt, ust)
        return (a * maske(P, t) if maske else a) - .06 * amp
    return f


def diller_isin(amp, acisal, boyuna, merkez, akis, yuk=.4, ince=.28, seed=3, alt=.42, ust=.86, yir=None):
    """merkezden dışa yatan diller (patlama, sıçrama): akis(t) = dışa kayma miktarı, yir(t) = sönerken yenme"""
    m = np.array(merkez, float)
    def f(P, e, t):
        d = P - m; d = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-6); yan = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
        q = P - (d * (1 - yuk * .5) + yan * .4 + np.array([0, 0, yuk])) * e[:, None]
        d = q - m; r = np.linalg.norm(d, axis=1)[:, None] + 1e-6; d = d / r; k = akis(t)
        n1 = gurultu(d * acisal + d * (r * boyuna - k) + 20, 0, seed); n2 = gurultu(d * acisal * 2.1 + d * (r * boyuna * 2.4 - k * 2) + 40, 0, seed + 1)
        y = yir(t) if yir else 0
        return amp * sivri(n1, alt, ust) + amp * ince * sivri(n2, alt, ust) - .05 * amp - y * (1.25 - .95 * (n1 * .7 + n2 * .3))
    return f
