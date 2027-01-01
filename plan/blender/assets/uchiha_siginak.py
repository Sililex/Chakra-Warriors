"""Uchiha Siginagi (Sasuke - Itachi son dovusu). Kaynak: refs/places/uchiha_siginagi (anime: Uchiha_Hideout.png dis gorunus,
Uchiha_Hideout_Throneroom.png taht salonu) + wiki: "teras teras dag, her katta orman; iki yaninda daga baglanan iki kule; icinde buyuk toplanti
salonu, kapisinin iki yaninda Uchiha armasi; onde kursu uzerinde taht ve yaninda kucuk masa; tahtin iki yaninda Uchiha armasi, altinda iki
tomoe; tahtin arkasinda 狐 yazili, sekiz girdapli pano; duvarlarda cokukler. Kirin ile tamamen yikildi".
Ortak tasarim: 6 katli teras dag (katlar gri-oker yar duvar, setlerin ustu yosun/cimen; agaclar parselde), bir yanda katlari baglayan tas
merdiven; iki yanda beyaz-gri beton kule: dikey ayak + daga uzanan yatay kol (koseli kanca bicimi); tepede alcak duz catili bina (cati =
dovus alani, korkuluk ve bacalar), icinde taht salonu (yesil-gri koyu tas, kursu, taht, pano, armali kapi).
Ciktilar: uc_dag (teras dag + merdiven, ic carpisma), uc_kule (kanca kule), uc_tepe (tepe binasi + taht salonu ici), uc_tepe_y (Kirin sonrasi
yikik: cati yok, duvarlar kirik, moloz), uc_moloz (yikinti parcasi)
blender -b --python uchiha_siginak.py   (UC_SADECE=ad)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("UC_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)
KAT = [(118., 0.), (100., 13.), (82., 26.), (64., 38.), (47., 50.), (31., 61.)]   # (yaricap, kat tabani z); tepe duzlugu 72
TEPE = 72.; YD = 11.   # kat duvari yuksekligi ~ 11-13


def uv_dunya(r, sc=6.):
    """kutularin UV'si dunya olceginde (doku buyuk yuzeye gerilip temiz gorunmesin)"""
    for o in r.children_recursive:
        if o.type != 'MESH' or o.name.endswith('-colonly') or o.name.endswith('_g'): continue
        bm = bmesh.new(); bm.from_mesh(o.data); uvl = bm.loops.layers.uv.verify(); mw = o.matrix_world
        for f in bm.faces:
            n = (mw.to_3x3() @ f.normal)
            for l in f.loops:
                p = mw @ l.vert.co
                l[uvl].uv = (p.y / sc, p.z / sc) if abs(n.x) > max(abs(n.y), abs(n.z)) else ((p.x / sc, p.z / sc) if abs(n.y) > abs(n.z) else (p.x / sc, p.y / sc))
        bm.to_mesh(o.data); bm.free()


def teras_bm(seed):
    """her kat: yar duvari (dikey, hafif egik) + ustunde set (cimen). Duvar yuzleri mat 0 (uc_yar), set ustleri mat 1 (uc_cimen)."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); seg = 72; o = V((seed, 3, 1))
    def r_(r, a, z): return r * (1 + .035 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, z * .05)) + o))
    zs = [k[1] for k in KAT] + [TEPE]
    prev = None
    for i, (r, z0) in enumerate(KAT):
        z1 = zs[i + 1]; rn = KAT[i + 1][0] if i + 1 < len(KAT) else 0.
        dis = [bm.verts.new((math.cos(a) * r_(r, a, z0) , math.sin(a) * r_(r, a, z0), z0 - (3 if i == 0 else 0))) for a in [math.tau * j / seg for j in range(seg)]]
        ust = [bm.verts.new((math.cos(a) * r_(r * .985, a, z1), math.sin(a) * r_(r * .985, a, z1), z1)) for a in [math.tau * j / seg for j in range(seg)]]
        for j in range(seg):
            f = bm.faces.new((dis[j], dis[(j + 1) % seg], ust[(j + 1) % seg], ust[j])); f.material_index = 0
            for l, (u, v) in zip(f.loops, ((j, z0), (j + 1, z0), (j + 1, z1), (j, z1))): l[uvl].uv = (u * math.tau * r / seg / 10, v / 10)
        if prev is not None:   # alt katin seti: alt duvarin tepesinden bu katin dibine (halka)
            for j in range(seg):
                f = bm.faces.new((prev[j], prev[(j + 1) % seg], dis[(j + 1) % seg], dis[j])); f.material_index = 1
                for l in f.loops: l[uvl].uv = (l.vert.co.x / 12, l.vert.co.y / 12)
        prev = ust
    c = bm.verts.new((0, 0, TEPE));
    for j in range(seg):
        f = bm.faces.new((prev[j], prev[(j + 1) % seg], c)); f.material_index = 2
        for l in f.loops: l[uvl].uv = (l.vert.co.x / 8, l.vert.co.y / 8)
    bm.normal_update()
    for f in bm.faces:   # yar duvarinda sarkan yesillik seritleri (anime: her katin ust kenarindan sarkan cali)
        if f.material_index == 0:
            c_ = f.calc_center_median(); top = min([z for z in zs if z >= c_.z - .1] or [TEPE])
            if top - c_.z < 3.5 + 3 * noise.noise(c_ * .1 + o): f.material_index = 1
    return bm


def merdiven(r, ad, ms):
    """katlari baglayan tas merdiven: guney yuzunde (-y), her katin duvarina yaslanan basamak dizisi + carpisma rampasi"""
    for i in range(len(KAT)):
        rr, z0 = KAT[i]; z1 = KAT[i + 1][1] if i + 1 < len(KAT) else TEPE
        n = int((z1 - z0 + (3 if i == 0 else 0)) / .5); x0 = -6. + (i % 2) * 3; zb = z0 - (3 if i == 0 else 0)
        y0 = -rr - 6.2 + .5; L = 6.2
        for k in range(n):   # basamak: duvarin onunde, disaridan iceri dogru yukselir
            t = k / n; y = -rr - L * (1 - t); z = zb + (z1 - zb) * t
            K.box(r, '%s_b%d_%d' % (ad, i, k), (x0, y + L / n / 2 + .0, z - .25), (4.4, L / n + .05, .5 + (z - zb)), ms[3])
        K.ramp_col(r, '%s_r%d' % (ad, i), x0 - 2.2, x0 + 2.2, -rr - L, -rr + .3, zb, z1)


def dag(ad, seed):
    K.reset(); r = K.root(ad); ms = [T('uc_yar'), T('uc_cimen'), T('uc_tas_zemin'), T('uc_tas')]
    bm = teras_bm(seed)
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=False)
    for m in ms[1:3]: o.data.materials.append(m)
    c = o.copy(); c.data = o.data.copy(); c.name = ad + '_g-colonly'
    for col in o.users_collection: col.objects.link(c)
    c.parent = r
    merdiven(r, ad, ms)
    uv_dunya(r)
    finish(r, ad, views=((20, 6), (-80, 14), (40, 50)))


def kule(ad):
    """kanca kule: 9x9 m kare ayak 58 m; tepeden daga dogru 34 m yatay kol, ucunda 10 m asagi donen dirsek. beyaz-gri beton, kenar seritleri"""
    K.reset(); r = K.root(ad); mb, mk = T('uc_beton'), T('uc_beton_k')
    K.box(r, ad + '_ayak', (0, 0, 29), (9, 9, 58), mb, col=True)
    K.box(r, ad + '_kol', (17, 0, 54), (34, 8, 8), mb, col=True)
    K.box(r, ad + '_dirsek', (31, 0, 46), (6, 8, 10), mb, col=True)
    K.box(r, ad + '_tac', (0, 0, 58.6), (10.4, 10.4, 1.2), mk)
    for z in (12, 26, 40):
        K.box(r, ad + '_serit%d' % z, (0, 0, z), (9.3, 9.3, .7), mk)
    for k in range(4):   # pencere yariklari
        K.box(r, ad + '_yarik%d' % k, (4.55, 0, 16 + k * 9), (.3, 1.2, 4.5), T('uc_karanlik'))
    uv_dunya(r)
    finish(r, ad, views=((20, 6), (-70, 12), (90, 30)))


def salon(r, ad, ms, yikik=False, seed=1):
    """tepe binasi: 40 x 30 m, duvar 9 m; icinde taht salonu. Kapi guneyde (-y). Cati duz, korkuluklu; bacalar.
    ms: duvar, ic tas, zemin, taht, pano, karanlik"""
    W, D, Hh, t = 40., 30., 9., 1.2; Rn = random.Random(seed)
    def duvar(n, c, s, kirik=0.):
        if yikik and kirik:
            # kirik duvar: ust kenari dis dis; parcalara bol
            k = int(max(s[0], s[1]) / 3)
            for i in range(k):
                h_ = s[2] * Rn.uniform(.15, .75) if Rn.random() < .8 else s[2]
                if s[0] > s[1]: K.box(r, '%s%d' % (n, i), (c[0] - s[0] / 2 + (i + .5) * s[0] / k, c[1], h_ / 2), (s[0] / k + .02, s[1], h_), ms[0], col=True)
                else: K.box(r, '%s%d' % (n, i), (c[0], c[1] - s[1] / 2 + (i + .5) * s[1] / k, h_ / 2), (s[0], s[1] / k + .02, h_), ms[0], col=True)
        else: K.box(r, n, c, s, ms[0], col=True)
    # kuzey, dogu, bati duvar; guneyde kapi bosluklu iki parca + kapi lentosu
    duvar(ad + '_dK', (0, D / 2, Hh / 2), (W, t, Hh), 1)
    duvar(ad + '_dD', (W / 2, 0, Hh / 2), (t, D, Hh), 1)
    duvar(ad + '_dB', (-W / 2, 0, Hh / 2), (t, D, Hh), 1)
    for sx in (-1, 1): duvar(ad + '_dG%d' % sx, (sx * (W / 4 + 2), -D / 2, Hh / 2), (W / 2 - 4, t, Hh), 1)
    if not yikik: K.box(r, ad + '_lento', (0, -D / 2, Hh - 1.5), (8, t, 3), ms[0], col=True)
    K.box(r, ad + '_zemin', (0, 0, -.2), (W, D, .4), ms[2], col=True)
    # ic kaplama: koyu yesil-gri tas (salonun ici), duvar cokukleri (anime)
    for (n, c, s) in ((ad + '_iK', (0, D / 2 - t / 2 - .06, Hh / 2), (W - 2 * t, .1, Hh)), (ad + '_iD', (W / 2 - t / 2 - .06, 0, Hh / 2), (.1, D - 2 * t, Hh)),
                      (ad + '_iB', (-W / 2 + t / 2 + .06, 0, Hh / 2), (.1, D - 2 * t, Hh))):
        if not yikik: K.box(r, n, c, s, ms[1])
    if not yikik:
        K.box(r, ad + '_cati', (0, 0, Hh + .4), (W + 1, D + 1, .8), ms[0], col=True)
        for sx in (-1, 1):   # cati korkulugu
            K.box(r, ad + '_kork%d' % sx, (sx * (W / 2 + .3), 0, Hh + 1.3), (.5, D + 1, 1.), ms[0], col=True)
            K.box(r, ad + '_korkY%d' % sx, (0, sx * (D / 2 + .3), Hh + 1.3), (W + 1, .5, 1.), ms[0], col=True)
        for (x, y) in ((-12, 8), (13, 9), (6, -9)):   # bacalar (anime: catida cikintilar)
            K.box(r, ad + '_baca%d' % x, (x, y, Hh + 2.6), (2.2, 2.2, 3.6), ms[0], col=True)
        K.ramp_col(r, ad + '_catiR', W / 2 + .8, W / 2 + 4.8, -D / 2, D / 2 - 4, 0., Hh + .8)   # catiya cikan dis merdiven (dogu)
        for k in range(20):
            z = Hh * (k + .5) / 20; y = -D / 2 + (D - 4) * (k + .5) / 20
            K.box(r, ad + '_cm%d' % k, (W / 2 + 2.8, y, z / 2), (4, (D - 4) / 20 + .05, z), ms[0])
    # kursu + taht + masa + pano (salon kuzey ucu)
    K.box(r, ad + '_kursu', (0, D / 2 - 5, .5), (14, 8, 1.0), ms[1], col=True)
    for k in range(3): K.box(r, ad + '_kb%d' % k, (0, D / 2 - 9.5 - k * .5, .17 + k * .0), (6, .5, .34 * (3 - k)), ms[1], col=True)
    tz = 1.0
    if not yikik:
        K.box(r, ad + '_taht_ot', (0, D / 2 - 4.5, tz + .6), (2.6, 2.2, 1.2), ms[3], col=True)
        K.box(r, ad + '_taht_sirt', (0, D / 2 - 3.5, tz + 2.2), (2.6, .5, 3.2), ms[3])
        for sx in (-1, 1):
            K.box(r, ad + '_taht_kol%d' % sx, (sx * 1.6, D / 2 - 4.5, tz + 1.4), (.6, 2.2, .6), ms[3])
            K.cyl(r, ad + '_taht_top%d' % sx, (sx * 1.15, D / 2 - 3.5, tz + 4.0), .32, .6, ms[3], segs=10)
            # tahtin iki yaninda Uchiha armasi (yelpaze: ust kirmizi, alt beyaz) + altinda tomoe
            K.cyl(r, ad + '_arma_k%d' % sx, (sx * 3.4, D / 2 - 3.7, tz + 2.7), .7, .12, ms[6], segs=20, axis='Y')
            K.cyl(r, ad + '_arma_b%d' % sx, (sx * 3.4, D / 2 - 3.68, tz + 2.2), .62, .12, ms[7], segs=20, axis='Y', r2=.62)
            K.cyl(r, ad + '_tomoe%d' % sx, (sx * 3.4, D / 2 - 3.7, tz + 1.0), .28, .12, ms[6], segs=12, axis='Y')
        K.box(r, ad + '_masa', (2.9, D / 2 - 5.2, tz + .45), (1.2, .8, .9), ms[3])
        K.box(r, ad + '_pano', (0, D / 2 - t - .1, 5.4), (6.5, .1, 6.6), ms[4])   # 狐 + sekiz girdap (doku)
        # salon kapisinin iki yaninda Uchiha armasi (ic)
        for sx in (-1, 1):
            K.cyl(r, ad + '_karma_k%d' % sx, (sx * 5.5, -D / 2 + t / 2 + .1, 5.5), 1.2, .12, ms[6], segs=20, axis='Y')
            K.cyl(r, ad + '_karma_b%d' % sx, (sx * 5.5, -D / 2 + t / 2 + .12, 4.7), 1.05, .12, ms[7], segs=20, axis='Y')
    else:   # yikik: devrilmis taht, moloz yigini
        o = K.box(r, ad + '_taht_dev', (1.5, D / 2 - 6.5, 1.6), (2.6, 3.4, 1.2), ms[3], col=True); o.rotation_euler = (0, .4, .6)
        for i in range(40):
            x, y = Rn.uniform(-W / 2 - 6, W / 2 + 6), Rn.uniform(-D / 2 - 6, D / 2 + 6); s = Rn.uniform(.8, 3.2)
            b = K.box(r, ad + '_mol%d' % i, (x, y, s * .3), (s, s * Rn.uniform(.5, 1), s * Rn.uniform(.3, .7)), ms[0], col=(s > 2.2))
            b.rotation_euler = (Rn.uniform(-.4, .4), Rn.uniform(-.4, .4), Rn.uniform(0, 6.28))


def tepe(ad, yikik=False):
    K.reset(); r = K.root(ad)
    ms = [T('uc_beton'), T('uc_ic_tas'), T('uc_ic_zemin'), T('uc_taht'), T('uc_pano'), T('uc_karanlik'), K.mat('uc_kirmizi', (0.62, 0.09, 0.08)), K.mat('uc_beyaz', (0.9, 0.88, 0.84))]
    salon(r, ad, ms, yikik, seed=7)
    uv_dunya(r)
    finish(r, ad, views=((20, 22), (-140, 25), (90, 60)))


def moloz(ad, seed):
    K.reset(); r = K.root(ad); Rn = random.Random(seed); m = T('uc_beton')
    for i in range(14):
        a = Rn.uniform(0, 6.28); d = Rn.uniform(0, 7); s = Rn.uniform(.8, 3.5)
        b = K.box(r, ad + '_%d' % i, (math.cos(a) * d, math.sin(a) * d, s * .3), (s, s * Rn.uniform(.5, 1), s * Rn.uniform(.3, .6)), m, col=(s > 2.4))
        b.rotation_euler = (Rn.uniform(-.5, .5), Rn.uniform(-.5, .5), Rn.uniform(0, 6.28))
    uv_dunya(r)
    finish(r, ad, views=((30, 14), (-60, 20)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE in ad
    if J('uc_dag'): dag('uc_dag', 3)
    if J('uc_kule'): kule('uc_kule')
    if J('uc_tepe_y'): tepe('uc_tepe_y', True)
    if SADECE in ('', 'uc_tepe'): tepe('uc_tepe')
    if J('uc_moloz'): moloz('uc_moloz', 9)
    print('UC_OK')
