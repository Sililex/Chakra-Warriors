"""Myoboku Dagi (kurbaga diyari). Kaynak: refs/places/myoboku/ (anime: Myobokuzan.PNG, Kutsal Yag Cesmesi), Storm Rev sahnesi
(_tmp/kopru/vid/myoboku.jpg). Ortak tasarim: yosunlu yatik TESTI bicimli kurbaga evleri (kare pencereli), kemer gibi egilen DEV YAPRAKLAR
(ince uzun sap, kalp yaprak, ucundan yag damlar), sisli YOSUNLU KAYA KULELERI, kirmizi lekeli yosunlu KUBBE kayalar, sira sira dua eden
yosunlu KURBAGA HEYKELLERI (tasa donmus ogrenciler), kirmizi sapkali mantarlar, yuvarlak tas dizili alcak DUVAR, yar duvarli avlu icinde
KUTSAL YAG CESMESI (oyukta semsiyeli kurbaga heykeli borudan yag doker, es merkezli izli havuz). Hepsi yikilabilir: _y halleri.
Ciktilar: mb_testi_a/_b, mb_testi_y, mb_yaprak_a/_b, mb_kule_a/_b, mb_kubbe, mb_heykel_a/_b, mb_heykel_y, mb_mantar, mb_duvar, mb_cesme
blender -b --python myoboku.py   (MB_SADECE=ad ile tek cikis)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("MB_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)


def lathe(prof, seg, seed, mi_fn=None, bump=.04):
    """prof: [(r, z)] alttan uste (ic duvar icin geri donebilir). u = aci, v = z. mi_fn(i, j, r, z) -> malzeme indeksi"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); o = V((seed, seed * .7, 0)); rows = []
    for i, (r, z) in enumerate(prof):
        row = []
        for j in range(seg):
            a = math.tau * j / seg; p = V((math.cos(a), math.sin(a), z * .15))
            rr = r * (1 + bump * noise.noise(p * 2.2 + o))
            row.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(seg):
            f = bm.faces.new((rows[i][j], rows[i][(j + 1) % seg], rows[i + 1][(j + 1) % seg], rows[i + 1][j]))
            if mi_fn: f.material_index = mi_fn(i, j, prof[i][0], prof[i][1])
            zs = (prof[i][1], prof[i][1], prof[i + 1][1], prof[i + 1][1])
            for l, (jj, zz) in zip(f.loops, ((j, zs[0]), (j + 1, zs[1]), (j + 1, zs[2]), (j, zs[3]))):
                l[uvl].uv = (jj / seg * 2 * math.pi * max(1., prof[i][0]) / 8., zz / 8.)
    bm.normal_update(); return bm


def rot_bm(bm, ax, ang, at=(0, 0, 0)):
    bmesh.ops.rotate(bm, verts=bm.verts, cent=V(at), matrix=M.Rotation(ang, 3, ax)); return bm


def kure_bm(bm, c, s, seed, nz=.12, mi=0, sub=3, uvl=None):
    """bm'ye deforme kure ekler (heykel / kubbe parcasi)"""
    t = bmesh.new(); bmesh.ops.create_icosphere(t, subdivisions=sub, radius=1.); o = V((seed, seed * 1.3, 2))
    for v in t.verts:
        p = v.co.copy(); d = 1 + nz * noise.noise(p * 1.7 + o)
        v.co = V((c[0] + p.x * s[0] * d, c[1] + p.y * s[1] * d, c[2] + p.z * s[2] * d))
    me = bpy.data.meshes.new('t'); t.to_mesh(me); t.free()
    n0 = len(bm.faces); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index = mi
    return bm


def kutu_uv(bm, sc=6.):
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            p = l.vert.co
            l[uvl].uv = (p.y / sc, p.z / sc) if abs(n.x) > max(abs(n.y), abs(n.z)) else ((p.x / sc, p.z / sc) if abs(n.y) > abs(n.z) else (p.x / sc, p.y / sc))


def yosun_ust(bm, seed, esik=.5, mi=1, kes=-.25):
    o = V((seed, 3, 1)); bm.normal_update()
    for f in bm.faces:
        if f.material_index == 0 and f.normal.z > esik and noise.noise(f.calc_center_median() * .35 + o) > kes: f.material_index = mi


# ------------------------------------------------------------------ testi kurbaga evi
def testi_bm(H, R0, seed, kirik=False):
    """yatik testi: govde - boyun - agiz; ic duvar koyu. pencereler: govde bandinda kare yuzler koyu malzeme"""
    Rn = random.Random(seed)
    prof = []
    for k in range(15):
        t = k / 14; z = H * t
        r = R0 * (.62 + .38 * math.sin(math.pi * min(1, t / .72)) ** .7) if t < .72 else R0 * (.5 - .14 * math.sin(math.pi * (t - .72) / .28 * .9))
        prof.append((r, z))
    prof.append((R0 * .62, H * 1.02)); prof.append((R0 * .66, H * 1.06))   # agiz dudagi
    prof.append((R0 * .54, H * 1.04)); prof.append((R0 * .42, H * .86))   # ic duvar (koyu)
    nprof = len(prof); win = set()
    for i in range(3, 10):
        for j in range(0, 40, 1):
            if i in (5, 7) and (j % 5 == 0) and Rn.random() < .7: win.add((i, j))
    def mi(i, j, r, z):
        if i >= nprof - 3: return 2
        if (i, j) in win: return 2
        return 0
    bm = lathe(prof, 40, seed, mi)
    o = V((seed, 1, 5)); bm.normal_update()
    for f in bm.faces:   # yosun: ust taraf ve dip
        if f.material_index == 0 and (noise.noise(f.calc_center_median() * .1 + o) > .32 or (f.normal.z > .55 and noise.noise(f.calc_center_median() * .3 + o) > -.1)): f.material_index = 1
    if kirik:   # yikik: ust yarisi kopmus (agiz tarafi silinir), kirik kenar
        sil = [f for f in bm.faces if f.calc_center_median().z > H * (.5 + .12 * noise.noise(f.calc_center_median() * .3 + o))]
        bmesh.ops.delete(bm, geom=sil, context='FACES')
    return bm


def testi(ad, seed, H, R0, egim, kirik=False):
    K.reset(); r = K.root(ad); ms = [T('mb_testi'), T('mb_yosun'), T('mb_pencere')]
    bm = testi_bm(H, R0, seed, kirik)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -H * .08))
    rot_bm(bm, 'Y', egim)   # yana yatik
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True)
    for m in ms[1:]: o.data.materials.append(m)
    for k in range(3):   # carpisma: testi ekseni boyunca uc silindir
        t = (k + .5) / 3 * (.5 if kirik else 1.); z = H * t; rr = R0 * (.95 if k < 2 else .6)
        c = M.Rotation(egim, 3, 'Y') @ V((0, 0, z - H * .08))
        K.cyl(r, ad + '_c%d-colonly' % k, tuple(c), rr, H / 3, None, segs=10).rotation_euler = (0, egim, 0)
    if kirik:   # kopan parcalar yerde
        Rn = random.Random(seed)
        for i in range(6):
            a = Rn.uniform(0, 6.28); d = Rn.uniform(R0 * 1.3, R0 * 2.4)
            b2 = bmesh.new(); kure_bm(b2, (0, 0, 0), (Rn.uniform(1, 2.6), Rn.uniform(.8, 2), Rn.uniform(.5, 1.2)), seed + i, .3, 0, 2)
            kutu_uv(b2); g = K.mesh_obj(r, ad + '_p%d' % i, b2, ms[0], smooth=True); g.location = (math.cos(a) * d, math.sin(a) * d, .3)
            g.rotation_euler = (Rn.uniform(-.5, .5), Rn.uniform(-.5, .5), a)
    finish(r, ad, views=((30, 12), (-60, 18), (120, 40)))


# ------------------------------------------------------------------ dev yaprak bitkisi
def yaprak(ad, seed, H, L, W):
    """ince uzun sap egilerek yukselir; ucunda sarkik kalp yaprak (kenarlari asagi kivrik, ucu damla)"""
    K.reset(); r = K.root(ad); Rn = random.Random(seed); ms = [T('mb_yaprak', two_sided=True), T('mb_yosun')]
    a = Rn.uniform(0, 6.28); yon = V((math.cos(a), math.sin(a), 0)); yan = V((-yon.y, yon.x, 0))
    # sap: egri tup
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); N = 18; seg = 10; rows = []
    P = [V((0, 0, 0)) + yon * (H * .35 * (k / N) ** 2) + V((0, 0, H * (k / N) ** .9)) for k in range(N + 1)]
    for k, p in enumerate(P):
        rr = (.9 - .5 * k / N) * H / 22.
        rows.append([bm.verts.new(p + V((math.cos(math.tau * j / seg) * rr, math.sin(math.tau * j / seg) * rr, 0))) for j in range(seg)])
    for k in range(N):
        for j in range(seg):
            f = bm.faces.new((rows[k][j], rows[k][(j + 1) % seg], rows[k + 1][(j + 1) % seg], rows[k + 1][j])); f.material_index = 1
            for l, (u, v) in zip(f.loops, ((j / seg, k / N * 4), ((j + 1) / seg, k / N * 4), ((j + 1) / seg, (k + 1) / N * 4), (j / seg, (k + 1) / N * 4))): l[uvl].uv = (u, v)
    # yaprak: s boy (0 sap ucu .. 1 yaprak ucu), t enine (-1..1); kalp: dipte iki lob geriye tasar
    top = P[-1]; ns, nt = 22, 14; G = []
    for i in range(ns + 1):
        s = i / ns; w = W * .5 * (math.sin(math.pi * min(1., s * 1.05)) ** .75) * (1 - .25 * s)
        row = []
        for j in range(nt + 1):
            t = -1 + 2 * j / nt
            geri = (1 - s) ** 3 * abs(t) * L * .18   # kalp lobu
            p = top + yon * (s * L - geri) + yan * (t * w) + V((0, 0, L * .12 * math.sin(math.pi * s * .8) - L * .55 * s ** 2.2 - abs(t) ** 2 * W * .16 + .3 * noise.noise(V((s * 4, t * 3, seed))) * W * .05))
            row.append(bm.verts.new(p))
        G.append(row)
    for i in range(ns):
        for j in range(nt):
            f = bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
            for l, (u, v) in zip(f.loops, ((j / nt, i / ns), ((j + 1) / nt, i / ns), ((j + 1) / nt, (i + 1) / ns), (j / nt, (i + 1) / ns))): l[uvl].uv = (u, v)
    bm.normal_update()
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True); o.data.materials.append(ms[1])
    for k in range(3):   # carpisma: yalniz sap (yaprak altindan gecilir)
        p0, p1 = P[k * N // 3], P[(k + 1) * N // 3]; c = (p0 + p1) / 2; d = p1 - p0
        cy = K.cyl(r, ad + '_c%d-colonly' % k, tuple(c), H / 20., d.length, None, segs=8)
        cy.rotation_mode = 'QUATERNION'; cy.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized())
    finish(r, ad, views=((20, 8), (-70, 14), (90, 40)))


# ------------------------------------------------------------------ yosunlu kaya kulesi
def kule(ad, seed, H, R0):
    """karst igne kaya: az kenarli, donuk halkali sivri kule (buyuk duz cel yuzleri) + yan omuz kulecikler; yukari bakan yuzler ve tepe yosun"""
    K.reset(); r = K.root(ad); Rn = random.Random(seed); ms = [T('mb_tas'), T('mb_yosun')]
    from _cliff_kit import spire_bm
    bm = spire_bm(R0, H, seed, segs=7, rings=7, apex_off=(Rn.uniform(-.1, .1) * R0, Rn.uniform(-.1, .1) * R0), bury=3., chips=3)
    for k in range(2):   # omuz kulecikler
        b2 = spire_bm(R0 * .5, H * Rn.uniform(.35, .55), seed + 10 + k, segs=6, rings=5, bury=3., chips=2)
        a = Rn.uniform(0, 6.28); bmesh.ops.translate(b2, verts=b2.verts, vec=(math.cos(a) * R0 * .7, math.sin(a) * R0 * .7, 0))
        me = bpy.data.meshes.new('t'); b2.to_mesh(me); b2.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.normal_update(); o_ = V((seed, 7, 3))
    for f in bm.faces:
        c = f.calc_center_median()
        f.material_index = 1 if (f.normal.z > .55 or (f.normal.z > .15 and noise.noise(c * .05 + o_) > .1) or c.z > H * .9) else 0
    kutu_uv(bm, 12.)
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=False); o.data.materials.append(ms[1])
    for k in range(4):
        z0 = H * k / 4; z1 = H * (k + 1) / 4; rr = R0 * (1 - (z0 + z1) / 2 / H) ** .85 * .85
        K.cyl(r, ad + '_c%d-colonly' % k, (0, 0, (z0 + z1) / 2), rr, z1 - z0, None, segs=10)
    finish(r, ad, views=((20, 4), (-70, 10), (60, 50)))


# ------------------------------------------------------------------ kirmizi lekeli yosunlu kubbe kaya
def kubbe(ad, seed, s):
    K.reset(); r = K.root(ad)
    bm = bmesh.new(); kure_bm(bm, (0, 0, -s[2] * .25), s, seed, .1, 0, 4); kutu_uv(bm, 8.)
    K.mesh_obj(r, ad + '_g', bm, T('mb_yosun_k'), smooth=True)
    K.cyl(r, ad + '-colonly', (0, 0, s[2] * .3), min(s[0], s[1]) * .92, s[2] * 1.3, None, segs=12)
    finish(r, ad, views=((30, 14), (-60, 20)))


# ------------------------------------------------------------------ dua eden kurbaga heykeli (tasa donmus ogrenci)
def heykel_bm(seed, kirik=False):
    bm = bmesh.new()
    kure_bm(bm, (0, 0, 1.5), (1.75, 1.5, 1.55), seed, .07)                 # govde (oturan, armut)
    for sx in (-1, 1):
        kure_bm(bm, (sx * 1.35, -.2, .65), (.75, 1.2, .62), seed + 1, .1)   # katlanmis arka bacak
        kure_bm(bm, (sx * .45, 1.15, 2.3), (.42, .55, .7), seed + 2, .1)    # dua eden kollar (gogus onunde birlesir)
        kure_bm(bm, (sx * .5, .65, .4), (.4, .7, .3), seed + 6, .1)         # on ayaklar
    kure_bm(bm, (0, 1.5, 2.75), (.32, .35, .55), seed + 3, .1)               # birlesik eller
    if not kirik:
        kure_bm(bm, (0, .3, 3.05), (1.95, 1.6, 1.0), seed + 4, .05)         # govdeye gomulu genis yassi bas
        kure_bm(bm, (0, 1.42, 2.72), (1.15, .2, .08), seed + 9, .02, 2)    # genis agiz cizgisi (koyu)
        for sx in (-1, 1): kure_bm(bm, (sx * 1.0, .5, 3.85), (.55, .55, .5), seed + 5, .04)   # tepede iri yuvarlak gozler
    bm.normal_update(); kutu_uv(bm, 4.); yosun_ust(bm, seed, .45, 1, -.1); return bm


def heykel(ad, seed, sc, kirik=False):
    K.reset(); r = K.root(ad); ms = [T('mb_tas'), T('mb_yosun')]
    bm = heykel_bm(seed, kirik); bmesh.ops.scale(bm, vec=(sc, sc, sc), verts=bm.verts)
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True); o.data.materials.append(ms[1]); o.data.materials.append(T('mb_pencere'))
    K.box(r, ad + '-colonly', (0, 0, (2.1 if kirik else 2.3) * sc), (3.6 * sc, 3.2 * sc, (4.2 if kirik else 4.6) * sc), None)
    if kirik:   # dusen bas yerde, yuzu yana
        b2 = bmesh.new(); kure_bm(b2, (0, 0, 0), (1.45, 1.3, .85), seed + 4, .1)
        for sx in (-1, 1): kure_bm(b2, (sx * .75, .2, .6), (.42, .42, .4), seed + 5, .05)
        b2.normal_update(); kutu_uv(b2, 4.); yosun_ust(b2, seed, .45, 1, -.1); bmesh.ops.scale(b2, vec=(sc, sc, sc), verts=b2.verts)
        g = K.mesh_obj(r, ad + '_bas', b2, ms[0], smooth=True); g.data.materials.append(ms[1])
        g.location = (3.2 * sc, 1.5 * sc, .7 * sc); g.rotation_euler = (1.2, .3, .8)
        K.box(r, ad + '_bas-colonly', g.location, (2.8 * sc, 2.4 * sc, 1.6 * sc), None)
    finish(r, ad, views=((30, 10), (-60, 16), (160, 20)))


# ------------------------------------------------------------------ kirmizi sapkali mantar kumesi
def mantar(ad, seed):
    K.reset(); r = K.root(ad); Rn = random.Random(seed); ms = [T('mb_mantar'), T('mb_toprak')]
    bm = bmesh.new()
    for i in range(5):
        a = Rn.uniform(0, 6.28); d = Rn.uniform(0, 1.6) if i else 0; h = Rn.uniform(.8, 2.6) * (1.3 if i == 0 else 1); x, y = math.cos(a) * d, math.sin(a) * d
        kure_bm(bm, (x, y, h * .5), (h * .12, h * .12, h * .5), seed + i, .08, 1, 2)        # sap
        kure_bm(bm, (x, y, h), (h * .42, h * .42, h * .2), seed + i + 9, .1, 0, 3)          # sapka
    kutu_uv(bm, 1.5); o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True); o.data.materials.append(ms[1])
    finish(r, ad, views=((30, 14), (-60, 20)))


# ------------------------------------------------------------------ yuvarlak taslardan alcak duvar (ustu cimen-yosun)
def duvar(ad, seed, L=12.):
    K.reset(); r = K.root(ad); Rn = random.Random(seed); ms = [T('mb_tas'), T('mb_yosun')]
    bm = bmesh.new(); x = -L / 2
    while x < L / 2:
        w = Rn.uniform(.7, 1.2); kure_bm(bm, (x + w / 2, Rn.uniform(-.1, .1), .5), (w * .55, .55, .5), seed + int(x * 10), .15, 0, 2); x += w * .95
        if Rn.random() < .7: kure_bm(bm, (x - w * .3, Rn.uniform(-.1, .1), 1.2), (w * .5, .5, .42), seed + int(x * 13), .15, 0, 2)
    kure_bm(bm, (0, 0, 1.6), (L * .52, .7, .28), seed, .2, 1, 3)   # ustte yosun-cimen ortu
    bm.normal_update(); kutu_uv(bm, 3.); yosun_ust(bm, seed, .6, 1, 0.)
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True); o.data.materials.append(ms[1])
    K.box(r, ad + '-colonly', (0, 0, .9), (L, 1.3, 1.8), None)
    finish(r, ad, views=((30, 14), (-60, 20)))


# ------------------------------------------------------------------ Kutsal Yag Cesmesi avlusu
def cesme(ad, seed):
    """U bicimli yar duvar (oker, tepesi yosun) icinde: arka duvarda yuksek oyuk, onunde semsiyeli kurbaga heykeli borudan yag doker;
    dibinde yuvarlak yag havuzu (es merkezli acik izler). Avlu agzi guneye (+y) acik."""
    K.reset(); r = K.root(ad); Rn = random.Random(seed)
    mt, my, mtp, myag, mp = T('mb_tas'), T('mb_yosun'), T('mb_toprak'), T('mb_yag'), T('mb_pencere')
    # yar duvar: 3/4 halka, R 24, kalinlik 5, yukseklik 20; arkada (-y) oyuk
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); RR, KL, HH = 24., 6., 26.; na, nz = 60, 10; o_ = V((seed, 2, 2))
    a0, a1 = math.radians(-215), math.radians(35); G = {}
    for s_, rad in (('d', RR + KL), ('i', RR)):
        for i in range(na + 1):
            a = a0 + (a1 - a0) * i / na
            for k in range(nz + 1):
                z = HH * k / nz * (1 + .08 * noise.noise(V((i * .2, 0, seed))))
                nd_ = .8 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, z * .2)) + o_)
                oy = 0.
                if s_ == 'i':   # arka duvarda oyuk: aci -90 civari, 6 m genis, 14 m yuksek
                    da = abs((a - math.radians(-90)) * RR)
                    if da < 5.5 and z < 22: oy = 5.5 * (1 - (da / 5.5) ** 4) * (1 - max(0, (z - 16) / 6) ** 2)
                rr = rad + nd_ + oy
                G[(s_, i, k)] = bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z - .5))
    for i in range(na):
        for k in range(nz):
            for s_, fl in (('d', False), ('i', True)):
                q = [G[(s_, i, k)], G[(s_, i + 1, k)], G[(s_, i + 1, k + 1)], G[(s_, i, k + 1)]]
                f = bm.faces.new(q[::-1] if fl else q)
                for l, (u, v) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))): l[uvl].uv = (u * (a1 - a0) / na * RR / 6, v * HH / nz / 6)
        f = bm.faces.new((G[('d', i, nz)], G[('d', i + 1, nz)], G[('i', i + 1, nz)], G[('i', i, nz)])); f.material_index = 1   # tepe yosun
        for l, (u, v) in zip(f.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))): l[uvl].uv = (u * .4, v)
    for e_, i in (('a', 0), ('b', na)):   # uclari kapat
        for k in range(nz):
            f = bm.faces.new((G[('d', i, k)], G[('i', i, k)], G[('i', i, k + 1)], G[('d', i, k + 1)]))
            for l, (u, v) in zip(f.loops, ((0, k), (KL, k), (KL, k + 1), (0, k + 1))): l[uvl].uv = (u / 6, v * HH / nz / 6)
    bm.normal_update()
    for f in bm.faces:   # ust kenardan sarkan yosun seritleri
        c = f.calc_center_median()
        if f.material_index == 0 and c.z > HH * (.84 + .14 * noise.noise(V((math.atan2(c.y, c.x) * 6, 0, seed)))): f.material_index = 1
    o = K.mesh_obj(r, ad + '_duvar', bm, T('mb_yar'), smooth=False); o.data.materials.append(my)
    for i in range(10):   # duvar carpismasi: kutular halka boyunca
        a = a0 + (a1 - a0) * (i + .5) / 10; c = V((math.cos(a), math.sin(a), 0)) * (RR + KL / 2 + .5)
        K.box(r, ad + '_dc%d-colonly' % i, (c.x, c.y, HH / 2), (KL + 1, (a1 - a0) / 10 * (RR + KL / 2) * 1.05, HH + 1), None, rot=(0, 0, a + math.pi / 2))
    # yag havuzu: arka duvarin dibinde, oyugun onunde; tas kenar + yag yuzeyi + es merkezli izler
    hc = V((0, -RR + 9, 0)); bm2 = bmesh.new()
    kure_bm(bm2, (hc.x, hc.y, .1), (8.2, 8.2, .55), seed + 1, .04, 0, 4)
    kutu_uv(bm2, 4.); g = K.mesh_obj(r, ad + '_kenar', bm2, mt, smooth=True)
    K.cyl(r, ad + '_yag', (hc.x, hc.y, .62), 7.4, .12, myag, segs=40)
    for k, rr in enumerate((10.5, 13., 15.5)):   # zemindeki es merkezli acik izler
        b3 = bmesh.new(); bmesh.ops.create_circle(b3, cap_ends=False, segments=64, radius=rr)
        bmesh.ops.extrude_edge_only(b3, edges=b3.edges[:]);
        for v in b3.verts[len(b3.verts) // 2:]: v.co = v.co * ((rr + .35) / rr)
        for v in b3.verts: v.co.z = .06; v.co.x += hc.x; v.co.y += hc.y
        kutu_uv(b3, 2.); K.mesh_obj(r, ad + '_iz%d' % k, b3, mtp)
    K.cyl(r, ad + '_kenar-colonly', (hc.x, hc.y, .3), 8.2, .6, None, segs=16)
    # oyuktaki heykel: semsiyeli oturan kurbaga, kucagindaki borudan havuza yag
    b4 = heykel_bm(seed + 5); bmesh.ops.scale(b4, vec=(1.5, 1.5, 1.5), verts=b4.verts)
    kure_bm(b4, (0, 0, 7.4), (2.6, 2.6, .55), seed + 7, .12, 0, 3)            # tas semsiye
    kure_bm(b4, (0, 0, 6.4), (.18, .18, 1.2), seed + 8, .05, 0, 2)            # semsiye sapi
    rot_bm(b4, 'Z', 0.); bmesh.ops.translate(b4, verts=b4.verts, vec=(0, -RR - 1.2, 0)); kutu_uv(b4, 4.); yosun_ust(b4, seed + 5, .45, 1, -.1)
    h = K.mesh_obj(r, ad + '_heykel', b4, mt, smooth=True); h.data.materials.append(my); h.data.materials.append(mp)
    K.box(r, ad + '_heykel-colonly', (0, -RR - 1.2, 3.4), (5.4, 4.8, 6.8), None)
    boru = K.cyl(r, ad + '_boru', (0, -RR + 2.2, 4.4), .35, 3.2, mt, segs=10, axis='Y')
    yag = K.cyl(r, ad + '_akis', (0, -RR + 3.8, 2.4), .3, 4.2, myag, segs=10, r2=.4)   # borudan havuza yag akisi
    # avlunun agzinda iki kucuk heykel nobetci
    for sx in (-1, 1):
        b5 = heykel_bm(seed + 20 + sx); bmesh.ops.translate(b5, verts=b5.verts, vec=(sx * 15, 14, 0)); kutu_uv(b5, 4.); yosun_ust(b5, seed, .45, 1, -.1)
        g5 = K.mesh_obj(r, ad + '_nobet%d' % sx, b5, mt, smooth=True); g5.data.materials.append(my); g5.data.materials.append(mp)
        K.box(r, ad + '_nobet%d-colonly' % sx, (sx * 15, 14, 2.3), (3.6, 3.2, 4.6), None)
    finish(r, ad, views=((20, 30), (-30, 22), (180, 45)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE in ad
    if J('mb_testi_a'): testi('mb_testi_a', 11, 22., 9., .55)
    if J('mb_testi_b'): testi('mb_testi_b', 12, 16., 6.5, 1.0)
    if J('mb_testi_y'): testi('mb_testi_y', 13, 20., 8., .4, kirik=True)
    if J('mb_yaprak_a'): yaprak('mb_yaprak_a', 21, 22., 16., 12.)
    if J('mb_yaprak_b'): yaprak('mb_yaprak_b', 22, 14., 10., 8.)
    if J('mb_kule_a'): kule('mb_kule_a', 31, 90., 26.)
    if J('mb_kule_b'): kule('mb_kule_b', 32, 60., 18.)
    if J('mb_kubbe'): kubbe('mb_kubbe', 41, (9., 8., 6.5))
    if J('mb_heykel_a'): heykel('mb_heykel_a', 51, 1.0)
    if J('mb_heykel_b'): heykel('mb_heykel_b', 52, 1.5)
    if J('mb_heykel_y'): heykel('mb_heykel_y', 53, 1.2, kirik=True)
    if J('mb_mantar'): mantar('mb_mantar', 61)
    if J('mb_duvar'): duvar('mb_duvar', 71)
    if J('mb_cesme'): cesme('mb_cesme', 81)
    print('MB_OK')
