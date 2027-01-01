"""Olu Agac Ormani (Kakuzu dovusu, Ates Ulkesi kuzeyi). Kaynak: Storm Rev "Forest of Dead Trees" kareleri (_tmp/kopru/vid/olu.jpg, olu_k/s2.jpg).
Ortak tasarim: cıplak sari-kahve toprak acikligi; cevresinde 5-7 m capli dev govdeler (gri-leylak kabuk, dipte yayilan payanda kokler,
altta dikey yosun seritleri, tepesi gorunmez); arka planda tepesi kirik olu agac sutunlari ormani (dalsiz, 10-30 m); capraz yatan
dev devrik govdeler (ustu yosunlu); yosunlu yuvarlak gri kayalar. Hepsi yikilabilir: kirik halleri ayri.
Ciktilar (orijin taban ortasi):
  oo_dev_a / oo_dev_b      : dev govde (6 m cap, 34 m, tepe kirik)            oo_dev_y : yikik dev govde (9 m kutuk + yikilmis parcalar)
  oo_sutun_a / _b / _c     : olu agac sutunu (2-3.4 m cap, 12-26 m, kirik tepe, dal kutukleri)   oo_sutun_y : yikik sutun
  oo_devrik_a / _b         : devrik dev govde (32 / 24 m, kok plakali)          oo_devrik_y : ikiye kirilmis devrik
  oo_kaya_a / _b           : yosunlu kaya
blender -b --python olu_orman.py   (OO_SADECE=ad ile tek cikis)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("OO_SADECE", "")


def mats():
    return [K.mat_tex('oo_kabuk', normal=False), K.mat_tex('oo_yosun', normal=False), K.mat_tex('oo_kesik', normal=False)]


def govde_bm(r0, h, seed, kok=1.0, lob=6, kirik=0.35, egim=(0., 0.), seg=28, alt=-1.5, yosun_h=0.45):
    """dikey govde: halkalar; dipte payanda kokler (lob sayisi kadar disa tasar), tepede kirik dis dis kenar + ici kesik odun.
    yosun: alt kisimda dikey akan seritler (gurultuyle). bm + malzeme indeksi yuzlerde."""
    R = random.Random(seed); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    nz = max(10, int(h / 1.6)); rings = []; o = V((R.uniform(-50, 50), R.uniform(-50, 50), R.uniform(-50, 50)))
    a0 = R.uniform(0, 6.28); top = []
    for j in range(seg):   # kirik tepe: her acida ayri yukseklik (dis dis)
        a = a0 + math.tau * j / seg
        top.append(h * (1 - kirik * (.5 + .5 * noise.noise(V((math.cos(a) * 2.3, math.sin(a) * 2.3, seed))) ) * R.uniform(.55, 1.0)) if kirik > 0 else h)
    for i in range(nz + 1):
        t = i / nz; ring = []
        for j in range(seg):
            a = a0 + math.tau * j / seg; z = alt + (top[j] - alt) * t
            fl = kok * (1.9 * math.exp(-(z - alt) / (r0 * 1.1)) + .45 * math.exp(-(z - alt) / (r0 * 3.0)))   # payanda yayilmasi
            lobe = max(0., math.cos(lob * (a - a0) + .6 * math.sin(3 * a))) ** 1.6
            rr = r0 * (1 + fl * (.45 + .9 * lobe)) * (1 - .12 * t)
            rr *= 1 + .07 * noise.noise(o + V((math.cos(a) * 1.4, math.sin(a) * 1.4, z * .12))) + .035 * math.cos(17 * a + z * .3)
            cx = egim[0] * (z / h) ** 2 * h; cy = egim[1] * (z / h) ** 2 * h
            ring.append(bm.verts.new((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(nz):
        for j in range(seg):
            q = [rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]]
            f = bm.faces.new(q); z = sum(v.co.z for v in q) / 4
            m_ = noise.noise(o + V((j * .7, 0, z * .025)))   # dikey yosun seritleri
            f.material_index = 1 if (z < alt + (h - alt) * yosun_h * (.45 + .9 * (m_ + .5)) and m_ > -.02) or (z < alt + 1.6) else 0
            for l, (ii, jj) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                l[uvl].uv = (jj / seg * math.tau * r0 / 8., rings[ii][jj % seg].co.z / 8.)
    # kirik tepe: ici kesik odun (merkez asagida, lifler disa)
    c = sum((v.co for v in rings[-1]), V()) / seg; c.z = min(v.co.z for v in rings[-1]) - r0 * .25; cv = bm.verts.new(c)
    for j in range(seg):
        f = bm.faces.new([rings[-1][j], rings[-1][(j + 1) % seg], cv]); f.material_index = 2
        for l in f.loops: l[uvl].uv = ((l.vert.co.x - c.x) / 3., (l.vert.co.y - c.y) / 3.)
    bm.normal_update()
    return bm


def govde_obj(r, ad, bm, ms, col_r=None, col_h=None, col_n=3):
    o = K.mesh_obj(r, ad, bm, ms[0], col=False, smooth=True)
    for m in ms[1:]: o.data.materials.append(m)
    if col_r:   # carpisma: ust uste silindirler (payanda dibi genis)
        for k in range(col_n):
            z0 = col_h * k / col_n; z1 = col_h * (k + 1) / col_n; rr = col_r * (1.6 if k == 0 else 1.0)
            K.cyl(r, '%s_c%d-colonly' % (ad, k), (o.location.x, o.location.y, (z0 + z1) / 2), rr, z1 - z0, None, segs=10)
    return o


def dal_kutugu(r, ad, m, at, yon, uz, kal):
    """olu dal kutugu: kisa, sivri biten egik koni"""
    o = K.cyl(r, ad, (0, 0, 0), kal, uz, m, segs=7, r2=kal * .25)
    o.rotation_euler = yon; o.location = at
    return o


def dev(ad, seed, egim):
    K.reset(); r = K.root(ad); ms = mats()
    bm = govde_bm(3.6, 36., seed, kok=1.0, lob=5, kirik=.18, egim=egim, yosun_h=.55)
    govde_obj(r, ad + '_g', bm, ms, col_r=3.3, col_h=34., col_n=4)
    finish(r, ad, views=((20, 6), (-70, 12), (40, 50)))


def sutun(ad, seed, r0, h, kirik):
    K.reset(); r = K.root(ad); ms = mats(); R = random.Random(seed)
    bm = govde_bm(r0, h, seed, kok=.7, lob=5, kirik=kirik, egim=(R.uniform(-.03, .03), R.uniform(-.03, .03)), seg=20, yosun_h=.2)
    govde_obj(r, ad + '_g', bm, ms, col_r=r0 * 1.1, col_h=h * .8, col_n=2)
    for i in range(R.randint(2, 5)):   # kirik dal kutukleri
        z = R.uniform(.35, .8) * h; a = R.uniform(0, 6.28)
        dal_kutugu(r, ad + '_dal%d' % i, ms[0], (math.cos(a) * r0 * .8, math.sin(a) * r0 * .8, z), (R.uniform(.7, 1.2), 0, a + math.pi / 2), R.uniform(1.5, 4.), r0 * R.uniform(.15, .25))
    finish(r, ad, views=((20, 6), (-70, 12), (40, 50)))


def devrik_bm(r0, L, seed, kok=True):
    """devrik govde: dikey govdeyi yatirir (x ekseni boyunca), yari gomulu; ust yuzler yosun"""
    bm = govde_bm(r0, L, seed, kok=.3 if kok else 0., lob=6, kirik=.3, seg=24, alt=0., yosun_h=0.)   # kok plakasi kisa (yatinca dev dikenlere donuyordu)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=M.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-L * .5, 0, r0 * .55))
    bm.normal_update()
    for f in bm.faces:
        if f.material_index != 2 and f.normal.z > .35 and noise.noise(f.calc_center_median() * .08 + V((seed, 0, 0))) > -.3: f.material_index = 1
    return bm


def devrik(ad, seed, L, r0):
    K.reset(); r = K.root(ad); ms = mats()
    govde_obj(r, ad + '_g', devrik_bm(r0, L, seed), ms)
    for k in range(4):   # carpisma: yatik silindirler (uzerinde yurunur)
        x = -L * .5 + L * (k + .5) / 4
        K.cyl(r, ad + '_c%d-colonly' % k, (x + (r0 if k == 0 else 0), 0, r0 * .55), r0 * (1.5 if k == 0 else 1.0), L / 4, None, segs=10, axis='X')
    finish(r, ad, views=((30, 14), (-60, 20), (90, 50)))


def kaya(ad, seed, s):
    K.reset(); r = K.root(ad); R = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.)
    o_ = V((seed, seed * 2, 0))
    for v in bm.verts:
        p = v.co.copy(); d = 1 + .22 * noise.noise(p * 1.3 + o_) + .08 * noise.noise(p * 3.1 + o_)
        v.co = V((p.x * s[0] * d, p.y * s[1] * d, max(p.z, -.45) * s[2] * d))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, s[2] * .3)); bm.normal_update()
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.material_index = 1 if (f.normal.z > .5 and noise.noise(f.calc_center_median() * .3 + o_) > -.25) else 0
        for l in f.loops: l[uvl].uv = ((l.vert.co.x + l.vert.co.y) / 6., l.vert.co.z / 6.)
    o = K.mesh_obj(r, ad + '_k', bm, K.mat_tex('oo_tas', normal=False), smooth=True); o.data.materials.append(K.mat_tex('oo_yosun', normal=False))
    K.box(r, ad + '-colonly', (0, 0, s[2] * .55), (s[0] * 1.7, s[1] * 1.7, s[2] * 1.4), None)
    finish(r, ad, views=((30, 14), (-60, 20)))


def yikik(ad, tur, seed):
    """yikim halleri: kalan kutuk + yere dusmus parcalar + kiymiklar"""
    K.reset(); r = K.root(ad); ms = mats(); R = random.Random(seed)
    if tur == 'dev':
        govde_obj(r, ad + '_kutuk', govde_bm(3.0, 9., seed, kok=1.0, lob=6, kirik=.55, yosun_h=.8), ms, col_r=3.3, col_h=8., col_n=2)
        for k, (L, rr_, a) in enumerate(((14., 2.6, .4), (11., 2.4, .9))):   # yikilmis ust parcalar
            g = govde_obj(r, ad + '_p%d' % k, devrik_bm(rr_, L, seed + k * 7, kok=False), ms)
            g.location = (math.cos(a) * (9 + L * .5 + k * 6), math.sin(a) * (9 + L * .5 + k * 6), 0); g.rotation_euler = (0, 0, a)
            K.cyl(r, ad + '_p%d-colonly' % k, g.location + V((0, 0, rr_ * .55)), rr_, L, None, segs=8, axis='X').rotation_euler = (0, 0, a)
    elif tur == 'sutun':
        govde_obj(r, ad + '_kutuk', govde_bm(1.4, 5., seed, kok=.7, lob=5, kirik=.6, seg=20, yosun_h=.6), ms, col_r=1.5, col_h=4.5, col_n=1)
        g = govde_obj(r, ad + '_p0', devrik_bm(1.2, 13., seed + 3, kok=False), ms); g.location = (11.5, 2.5, 0); g.rotation_euler = (0, 0, .25)
        K.cyl(r, ad + '_p0-colonly', (11.5, 2.5, .7), 1.2, 13., None, segs=8, axis='X').rotation_euler = (0, 0, .25)
    else:   # devrik ikiye kirilmis
        for k, (x, a) in enumerate(((-9., -.18), (9.5, .22))):
            g = govde_obj(r, ad + '_p%d' % k, devrik_bm(2.1, 15., seed + k, kok=(k == 0)), ms); g.location = (x, 0, 0); g.rotation_euler = (0, 0, a)
            K.cyl(r, ad + '_p%d-colonly' % k, (x, 0, 1.2), 2.1, 15., None, segs=8, axis='X').rotation_euler = (0, 0, a)
    m2 = ms[2]
    for i in range(18):   # kiymiklar: acik odun cubuklar
        a = R.uniform(0, 6.28); d = R.uniform(2, 9)
        o = K.cyl(r, ad + '_kiymik%d' % i, (math.cos(a) * d, math.sin(a) * d, .15), R.uniform(.08, .25), R.uniform(.8, 2.6), m2, segs=5, r2=.03, axis='X')   # yerde yatar
        o.rotation_euler = (0, R.uniform(-.2, .2), R.uniform(0, 6.28))
    finish(r, ad, views=((30, 14), (-60, 24)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE in ad
    if J('oo_dev_a'): dev('oo_dev_a', 3, (.02, .0))
    if J('oo_dev_b'): dev('oo_dev_b', 8, (-.015, .02))
    for ad, sd, r0, h, kr in (('oo_sutun_a', 11, 1.7, 24., .3), ('oo_sutun_b', 12, 1.2, 15., .45), ('oo_sutun_c', 13, 1.0, 26., .2)):
        if J(ad): sutun(ad, sd, r0, h, kr)
    if J('oo_devrik_a'): devrik('oo_devrik_a', 21, 32., 2.4)
    if J('oo_devrik_b'): devrik('oo_devrik_b', 22, 24., 1.8)
    if J('oo_kaya_a'): kaya('oo_kaya_a', 31, (4.2, 3.4, 3.0))
    if J('oo_kaya_b'): kaya('oo_kaya_b', 32, (2.4, 2.0, 1.8))
    if J('oo_dev_y'): yikik('oo_dev_y', 'dev', 41)
    if J('oo_sutun_y'): yikik('oo_sutun_y', 'sutun', 42)
    if J('oo_devrik_y'): yikik('oo_devrik_y', 'devrik', 43)
    print('OO_OK')
