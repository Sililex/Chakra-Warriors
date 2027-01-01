"""Bes Muhur Kanyonu (Akatsuki siginagi, Nehir Ulkesi). Kaynak refs/places/bes_muhur: Storm Rev "Five-Seal Barrier Cliff" kareleri (fs_*),
anime Five-Seal_Barrier.PNG (kaya yuzunde 禁 kagidi), Deidara_opening_passage.PNG (agiz nehir kenarinda).
Ortak tasarim: uzun duz kanyon; dik, sutun sutun bloklu soluk haki-gri kaya (yer yer kizil-kahve), sutun aralari koyu catlak, ustte yosun + calilar;
duvar oyugunda dev yuvarlak kaya (ortasinda 禁), onunde boyasiz ahsap torii; kiyilarda yari devrik ahsap cit, kubbe kumlu kayalar.
Ciktilar (orijin tabanda, on yuz -Y):
  bm_duvar_a / bm_duvar_b : 48 m duvar modulu, 42 m yuksek (yuz y~0, ust arkaya 6 m doner), carpisma kendi yuzunden
  bm_duvar_y              : yikik modul (ortasi oyulmus yara + dipte moloz)  -> yikim sistemi
  bm_kapi                 : oyuklu modul + tunel + 'seal_boulder' (kaya + 禁) + torii; orijin kayanin onundeki zemin (oyun: akatsuki_cave.gd)
  bm_kaya_kirik           : kirilmis muhur kayasinin parcalari (Sakura'nin yumrugu) -> yikim sistemi
  bm_cit / bm_cit_y       : kiyi citi 7,2 m (saglam / kirik)
  bm_tumsek_a / _b        : kubbe kumlu kaya
blender -b --python bes_muhur.py"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K, _cliff_kit as C, _int_kit as IK

SADECE = os.environ.get("BM_SADECE", "")


def orgu(r, ad, m, G, uv, smooth=True):
    bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); W = [[bm.verts.new(p) for p in s] for s in G]
    for i in range(len(G) - 1):
        for j in range(len(G[0]) - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; f = bm.faces.new([W[a][b] for a, b in q])
            for l, (a, b) in zip(f.loops, q): l[u].uv = uv(G[a][b])
    return K.mesh_obj(r, ad, bm, m, col=True, smooth=smooth)


def yosunla(o):   # basamak ustleri (yukari bakan yuz) yosun
    o.data.materials.append(K.mat_tex('bm_yosun', normal=False))
    for pl in o.data.polygons: pl.material_index = 1 if pl.normal.z > .5 else 0


def kaya_uv(p): return (p[0] / 12., p[2] / 12. + p[1] * .02)


LW, HD = 48., 42.


def duvar_y(seed, yara=False, oyuk=False):
    """y(x, z): iri bloklar -> sutunlar (4-9 m) dikeyde de 5-14 m'lik parcalara kirilir, her parca kendi derinliginde (+-3 m);
    aralari catlak, parca ustleri basamak (yosun); uclarda geriye kivrilir"""
    R = random.Random(seed); S = []; x = -LW / 2 - 2
    while x < LW / 2 + 2:
        w = R.uniform(3.6, 8.5); d = R.uniform(-2.6, 2.0); P = []; z = -4.
        while z < HD + 2: h = R.uniform(5, 14); P.append((z, z + h, d + R.uniform(-1.3, 1.3))); z += h
        S.append((x, x + w, P, R.uniform(-.025, .025))); x += w
    def f(x, z):
        for a, b, P, e in S:
            if a <= x < b: break
        for k, (z0, z1, d) in enumerate(P):
            if z0 <= z < z1: break
        t = (x - a) / (b - a); y = d - .7 * (1 - (2 * t - 1) ** 2) + e * z
        if k + 1 < len(P): y += (P[k + 1][2] - d) * (.5 + .5 * math.tanh((z - z1 + .5) / .35))   # ust parcaya keskin gecis
        y += 1.1 * max(0, 1 - min(x - a, b - x) / .6)                                              # sutun arasi catlak
        y += .2 * noise.noise(V((x * .35, z * .35, seed + 3))) + .45 * noise.noise(V((x * .05, z * .06, seed + 7)))
        y += 7 * max(0, (abs(x) - LW / 2 + 3) / 3) ** 2
        if yara:
            k_ = max(0, 1 - abs(x) / (4 + max(0, z - 8) * .55)) if z > 6 else 0
            y += 9 * k_ ** .6 * (.8 + .2 * noise.noise(V((x * .2, z * .2, 4))))
        if oyuk:
            r_ = math.hypot(x / 11.5, max(0, z - 7) / 10.5) if z > 7 else abs(x) / 11.5
            if r_ < 1: y += 7.5 * (1 - r_ ** 4) ** .5
        return y
    return f


def duvar(r, seed, yara=False, oyuk=False):
    f = duvar_y(seed, yara, oyuk); xs = [-LW / 2 - 2 + .5 * i for i in range(int((LW + 4) / .5) + 1)]
    zs = [-4 + 1.0 * i for i in range(int(HD + 4) + 1)]; G = [[(x, f(x, z), z) for x in xs] for z in zs]
    G.append([(x, y - .8, z + .9) for x, y, z in G[-1]]); G.append([(x, y + 4, z + 1.4) for x, y, z in G[-1]]); G.append([(x, y + 4, z - 2.8) for x, y, z in G[-1]])
    m = K.mat_tex('bm_kaya', normal=False); o = orgu(r, 'yuz', m, G, kaya_uv); yosunla(o)
    # carpisma: ayni yuzun seyrek hali (gorunenin kendi sekli)
    xs2 = xs[::4]; zs2 = zs[::3] + [zs[-1]]; G2 = [[(x, f(x, z) + .15, z) for x in xs2] for z in zs2]; G2.append([(x, y + 5, z + 1.2) for x, y, z in G2[-1]])
    bm = bmesh.new(); W = [[bm.verts.new(p) for p in s] for s in G2]
    for i in range(len(G2) - 1):
        for j in range(len(G2[0]) - 1): bm.faces.new([W[i][j], W[i][j + 1], W[i + 1][j + 1], W[i + 1][j]])
    K.mesh_obj(r, 'yuz-colonly', bm, None)
    return f


def yumru(r, ad, m, c, s, seed, sub=2, ez=0.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.)
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + .32 * noise.noise(d * 1.7 + V((seed, 0, 0))) + .12 * noise.noise(d * 4 + V((0, seed, 0)))
        q = V((d.x * s[0], d.y * s[1], d.z * s[2])) * k; q.z = max(q.z, -s[2] * ez) if ez else q.z; v.co = q + V(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return K.mesh_obj(r, ad, bm, m, col=True, smooth=True)


def calilar(r, f, R, n, alt=4.):
    """duvara tutunan cali kumeleri: basamaklarda + ust kenarda; iki tonlu yaprak kutlesi"""
    m1 = K.mat('M_bm_cali', (0.30, 0.44, 0.20)); m2 = K.mat('M_bm_cali_k', (0.22, 0.34, 0.16)); m3 = K.mat('M_bm_yosun', (0.42, 0.50, 0.28))
    for i in range(n):
        x = R.uniform(-LW / 2 + 3, LW / 2 - 3); z = HD - R.uniform(0, 3) if i % 3 == 0 else R.uniform(alt, HD - 4); y = f(x, z) - .3
        s = R.uniform(1.0, 2.4) * (1.4 if z > HD - 4 else 1)
        for k in range(R.randint(2, 4)):
            yumru(r, 'cali%d_%d' % (i, k), (m1, m2)[k % 2], (x + R.uniform(-1.2, 1.2) * s, y - s * .45, z + R.uniform(-.6, .9) * s), (s, s * .7, s * .75), i * 7 + k, 1)
        if R.random() < .6:   # altina sarkan yosun izi
            yumru(r, 'yosun%d' % i, m3, (x, y - .15, z - s * 1.3), (s * .55, .35, s * 1.2), i * 3, 1)


def parca(r, ad, m, c, s, seed):   # kirilmis kaya parcasi: az yuzlu, duz kirilma yuzeyleri (dis yuz kaya dokusu)
    R = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.)
    for _ in range(4):   # rastgele duzlemlerle kes
        n = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * R.uniform(.25, .42), plane_no=n, clear_outer=True)
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    for v in bm.verts: v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + V(c)
    u = bm.loops.layers.uv.new('UVMap')
    for f_ in bm.faces:
        for l in f_.loops: l[u].uv = ((l.vert.co.x + l.vert.co.y) / 2.5, (l.vert.co.z + .5 * l.vert.co.x) / 2.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return K.mesh_obj(r, ad, bm, m, col=True, smooth=False)


def finish(r, ad, views=((18, 8), (-40, 14), (60, 22))):
    C.finish(r, ad, views=views)


def tumsek(ad, seed, R_, H_):
    K.reset(); r = K.root(ad); m = K.mat_tex('bm_kum', normal=False); G = []; n = 28
    for i in range(15):
        t = i / 14; z = -2 + (H_ + 2) * (1 - (1 - t) ** 1.6); S = []
        for j in range(n + 1):
            a = j * math.tau / n; rr = R_ * max(.04, (1 - max(0, z) / H_) ** .42) * (1 + .12 * noise.noise(V((math.cos(a) * 1.4, math.sin(a) * 1.4, z * .1 + seed)))) * (1.06 if z < 0 else 1)
            S.append((math.cos(a) * rr, math.sin(a) * rr * .86, z + .3 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, seed)))))
        G.append(S)
    orgu(r, 'g', m, G, lambda p: (math.atan2(p[1], p[0]) / math.tau * 3, p[2] / 6))
    K.cyl(r, 'g-colonly', (0, 0, H_ * .35), R_ * .88, H_ * .7 + 2, None, segs=10, r2=R_ * .3)
    finish(r, ad, views=((20, 10), (-50, 20)))


def cit(ad, kirik):
    K.reset(); r = K.root(ad); m = K.mat_tex('bm_ahsap', normal=False); R = random.Random(9 + kirik)
    tops = []
    for i, x in enumerate((-3.6, 0, 3.6)):
        e = math.radians(R.uniform(-6, 6) + (34 if kirik and i == 2 else 0)); h = R.uniform(1.6, 1.85)
        o = K.box(r, 'dir%d' % i, (x + math.sin(e) * h / 2, 0, h / 2 - .35), (.26, .26, h + .7), m, rot=(0, e, R.uniform(-.1, .1)))
        tops.append((x + math.sin(e) * h, math.cos(e) * h - .35))
    for k, zk in enumerate((.55, 1.25)):
        for j in range(2):
            if kirik and j == 1 and k == 1:   # kirik ust kol: bir ucu yerde
                K.cyl(r, 'kol_k', (2.0, -.3, .55), .09, 3.6, m, segs=7, axis='X'); continue
            a = (-3.6, 0, 3.6)[j]; b = (-3.6, 0, 3.6)[j + 1]; za = zk + (tops[j][1] - 1.6) * .3; zb = zk + (tops[j + 1][1] - 1.6) * .3
            L = math.hypot(b - a, zb - za) + .3; o = K.cyl(r, 'kol%d%d' % (k, j), ((a + b) / 2, -.17, (za + zb) / 2), .085, L, m, segs=7, axis='X'); o.rotation_euler = (0, -math.atan2(zb - za, b - a), 0)
    K.box(r, 'c-colonly', (0, 0, .8), (7.4, .4, 1.6), None)
    finish(r, ad, views=((25, 8), (-60, 20)))


def torii(r, y0):
    m = K.mat_tex('bm_ahsap', normal=False); W2, Hh = 6.6, 13.
    for s in (-1, 1):
        K.cyl(r, 'tr_dir%d' % s, (s * W2, y0, Hh / 2 - .5), .8, Hh + 1, m, segs=12, r2=.7)
        K.cyl(r, 'tr_dir%d-colonly' % s, (s * W2, y0, Hh / 2), .6, Hh, None, segs=8)
    K.box(r, 'tr_nuki', (0, y0, Hh - 2.6), (W2 * 2 + 2.6, .6, .9), m)
    bm = bmesh.new(); n = 16; L = W2 * 2 + 5
    for i in range(n + 1):
        t = i / n; x = -L / 2 + L * t; z = Hh + .25 + .9 * (2 * t - 1) ** 4
        for yy, zz in ((-.75, 0), (.75, 0), (.75, 1.0), (-.75, 1.0)): bm.verts.new((x, y0 + yy, z + zz))
    bm.verts.ensure_lookup_table()
    for i in range(n):
        for k in range(4): bm.faces.new([bm.verts[i * 4 + k], bm.verts[i * 4 + (k + 1) % 4], bm.verts[(i + 1) * 4 + (k + 1) % 4], bm.verts[(i + 1) * 4 + k]])
    bm.faces.new([bm.verts[k] for k in range(4)]); bm.faces.new([bm.verts[n * 4 + k] for k in range(4)][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    u = bm.loops.layers.uv.new('UVMap')
    for f_ in bm.faces:
        for l in f_.loops: l[u].uv = (l.vert.co.x / 4, l.vert.co.z / 4 + l.vert.co.y)
    K.mesh_obj(r, 'tr_kasagi', bm, m)
    K.box(r, 'tr_gakuzuka', (0, y0, Hh - 1.3), (.5, .35, 2.2), m)


def muhur_kayasi(g):
    """oyunun 'seal_boulder' dugumu: kaya + 禁 kagidi (on yuz duz); orijin kayanin onundeki zemin, kaya merkezi y 5,6"""
    m = K.mat_tex('bm_kaya_kizil', 'bm_kaya', normal=False, tint=(0.92, 0.80, 0.74)); BR = 8.8; c = V((0, 5.6, 8.2))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.)
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + .07 * noise.noise(d * 2.2 + V((3, 0, 0))) + .03 * noise.noise(d * 6)
        q = V((d.x * BR, d.y * BR * .72, d.z * BR * .94)) * k
        if q.y < -5.2: q.y = -5.2 + (q.y + 5.2) * .08                      # yassi on yuz
        v.co = q + c
    u = bm.loops.layers.uv.new('UVMap')
    for f_ in bm.faces:
        for l in f_.loops: p = l.vert.co; l[u].uv = (math.atan2(p.x, p.y - 5.6) / math.tau * 4, p.z / 8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); K.mesh_obj(g, 'kaya', bm, m, col=True, smooth=True); bpy.context.view_layer.update()
    yumru(g, 'kaya_yosun', K.mat_tex('bm_yosun', normal=False), (1.2, 6.0, 8.2 + BR * .86), (3.4, 3.2, .7), 71, 2)
    paper = K.mat('M_bm_kagit', (0.95, 0.93, 0.86)); red = K.mat('M_bm_kirmizi', (0.74, 0.12, 0.10)); ty = min(v.co.y for v in g.children[0].data.vertices if abs(v.co.x) < 2.6 and abs(v.co.z - 8.6) < 3) - .05; TW = 4.6; zc = 8.6
    K.box(g, 'tag', (0, ty, zc), (TW, .02, TW * 1.25), paper)
    for k, (w, t) in enumerate(((TW - .14, .08), (TW - .40, .035))):
        for s in (-1, 1):
            K.box(g, 'tag_fv%d%d' % (k, s), (s * w / 2, ty - .015, zc), (t, .012, w * 1.25), red)
            K.box(g, 'tag_fh%d%d' % (k, s), (0, ty - .015, zc + s * w * .625), (w + t, .012, t), red)
    IK.kanji(g, 'tag_kanji', '禁', (0, ty - .02, zc - .1), 3.1, red, depth=.008)
    K.cyl(g, 'kaya-colonly', (0, 5.6, 8.2), BR * .9, BR * 1.8, None, segs=10, axis='Y')


def kapi():
    K.reset(); ad = 'bm_kapi'; r = K.root(ad)
    # duvar yuzu y ~ +3 (kaya 3 m disari tasar), oyuk 7,5 m derin
    yuzr = bpy.data.objects.new('bm_kapi_yuz', None); K._link(yuzr, r); yuzr.location = (0, 3.2, -2.0)
    f = duvar(yuzr, 41, oyuk=True); 
    dark = K.mat('M_bm_karanlik', (0.03, 0.03, 0.04), rough=1.)
    K.box(r, 'tunel', (0, 16.5, 7.0), (19, 8, 16), dark)
    K.box(r, 'tunel_zemin-colonly', (0, 14, -.4), (20, 14, .8), None)
    g = bpy.data.objects.new('seal_boulder', None); K._link(g, r); muhur_kayasi(g)
    torii(r, -19.)
    # kayanin dibinde dokulmus kucuk taslar + kum
    R = random.Random(5); mk = K.mat_tex('bm_kum', normal=False)
    for i in range(14):
        a = R.uniform(-1, 1); yumru(r, 'tas%d' % i, mk, (a * 13, R.uniform(-3, 2), .1), (R.uniform(.4, 1.3),) * 2 + (R.uniform(.3, .8),), i + 50, 1)
    finish(r, ad, views=((0, 6), (-35, 10), (30, 24)))


def kaya_kirik():
    K.reset(); ad = 'bm_kaya_kirik'; r = K.root(ad); m = K.mat_tex('bm_kaya_kizil', 'bm_kaya', normal=False, tint=(0.92, 0.80, 0.74)); R = random.Random(77)
    for i in range(26):   # irili ufakli kose parcalar: kirilma yuzleri duz (decimate ile koseli)
        s = R.uniform(.8, 3.6) if i > 5 else R.uniform(3.2, 4.6); a = R.uniform(-2.6, -.5) if i % 3 else R.uniform(-3.1, 3.1); d = R.uniform(2, 15) if i > 5 else R.uniform(0, 4)
        o = parca(r, 'p%d' % i, m, (math.sin(a) * d, 6 + math.cos(a) * d * .9, s * .45), (s, s * R.uniform(.6, 1), s * R.uniform(.5, .9)), i * 13)
        o.rotation_euler = (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))
        if s > 2: K.box(r, 'p%d-colonly' % i, o.location, (s * 1.3, s * 1.1, s * .9), None)
    paper = K.mat('M_bm_kagit', (0.95, 0.93, 0.86))
    K.box(r, 'kagit', (1.5, -2.5, .05), (1.4, 1.8, .02), paper, rot=(0, 0, .5))
    finish(r, ad, views=((10, 18), (-50, 35)))


if __name__ == '__main__':
    for ad, s_, yara in (('bm_duvar_a', 11, False), ('bm_duvar_b', 23, False), ('bm_duvar_y', 11, True)):
        if SADECE and SADECE not in ad: continue
        K.reset(); r = K.root(ad); f = duvar(r, s_, yara)
        if yara:   # dipte moloz yigini
            R = random.Random(3); m = K.mat_tex('bm_kaya', normal=False)
            for i in range(24):
                s = R.uniform(.8, 3.4); x = R.uniform(-9, 9); o = yumru(r, 'moloz%d' % i, m, (x, -R.uniform(1, 9) * (1 - abs(x) / 12), s * .3), (s, s * .8, s * .6), i + 90, 1); o.modifiers.new('d', 'DECIMATE').ratio = .4
                if s > 2.2: K.box(r, 'moloz%d-colonly' % i, o.location, (s * 1.4, s * 1.2, s * .9), None)
        finish(r, ad)
    if not SADECE or 'kapi' in SADECE: kapi()
    if not SADECE or 'kirik' in SADECE: kaya_kirik()
    if not SADECE or 'cit' in SADECE: cit('bm_cit', False); cit('bm_cit_y', True)
    if not SADECE or 'tumsek' in SADECE: tumsek('bm_tumsek_a', 1, 5.2, 6.4); tumsek('bm_tumsek_b', 2, 3.6, 4.6)
    print('BM_OK')
