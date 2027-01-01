"""Crashing Waves Coast (Storm 4 sahnesi; Dalga Ulkesi kiyisi). Kaynak: _tmp/kopru/vid/crash*.png arka plani (yuklemedeki sahne gorseli):
dalgalarin surekli carptigi kayalik kiyi; soluk pembe-mor katmanli kaya, denizden yukselen sivri kaya sutunlari, yukari firlayan beyaz kopuk.
Ciktilar: cw_sutun_a/_b/_c (denizde sivri kaya sutunlari: dipte koyu islak bant + beyaz tuz/midye bandi, tepede ot), cw_raf (dalgalarin
vurdugu yassi katmanli kaya sekisi, ustu yurunur), cw_yar (kiyi yari: yatay tabakali, alt tabakalar oyulmus), cw_sutun_y (yikik sutun kutugu).
blender -b --python kiyi_dalga.py   (CW_SADECE=ad)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish, spire_bm

SADECE = os.environ.get("CW_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)


def mats(): return [T('cw_kaya'), T('cw_islak'), T('cw_tuz'), T('cw_ot')]


def boya(bm, islak=3.2, tuz=1.4, ot_z=None, o_=V((0, 0, 0))):
    """yuze yukseklige gore malzeme: dip islak, ustunde tuz bandi, tepe duz yuzler ot; dunya olcekli UV"""
    uvl = bm.loops.layers.uv.verify(); bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal; w = .5 * noise.noise(c * .3 + o_)
        f.material_index = 1 if c.z < islak + w else (2 if c.z < islak + tuz + w else (3 if ot_z is not None and c.z > ot_z and n.z > .55 else 0))
        ax = 0 if abs(n.x) >= max(abs(n.y), abs(n.z)) else (1 if abs(n.y) >= abs(n.z) else 2)
        for l in f.loops:
            p = l.vert.co; l[uvl].uv = ((p.y, p.z) if ax == 0 else (p.x, p.z) if ax == 1 else (p.x, p.y))
            l[uvl].uv = (l[uvl].uv[0] / 6, l[uvl].uv[1] / 6)


def tabaka(bm, adim=2.2, derin=.35, o_=V((0, 0, 0))):
    """yatay tabakalar: her tabakanin alt kismi ice oyulur (kaynakta katman katman kaya)"""
    for v in bm.verts:
        p = v.co; t = (p.z / adim) % 1.; d = V((p.x, p.y, 0))
        if d.length > .1:
            k = 1 - derin * (1 - t) ** 3 * (1 + .3 * noise.noise(p * .4 + o_)) / max(1., d.length) * 3
            v.co = V((p.x * k, p.y * k, p.z))


def sutun(ad, seed, r, h, yikik=False):
    """denizden yukselen kaya sutunu: halka halka, yaricap yukari hafif daralir, yatay tabakalarin alti oyuk, duzensiz yassi tepe (ot)"""
    K.reset(); rt = K.root(ad); ms = mats(); o_ = V((seed, 1, 3)); Rn = random.Random(seed); hh = h * (.35 if yikik else 1.)
    bm = bmesh.new(); seg = 14; nz = int(hh / 1.1) + 6; rows = []
    for k in range(nz + 1):
        z = -6 + (hh + 6) * k / nz; t = max(0., z) / h; st = (z / 2.4) % 1.
        rr = r * (1 - .38 * t) * (1 - .14 * (1 - st) ** 3) * (1.08 if z < 0 else 1.)
        ring = []
        for j in range(seg):
            a = math.tau * j / seg; w = 1 + .22 * noise.noise(V((math.cos(a) * 1.3, math.sin(a) * 1.3, z * .04)) + o_) + .06 * noise.noise(V((a * 3, z * .5, seed)))
            ring.append(bm.verts.new((math.cos(a) * rr * w, math.sin(a) * rr * w, z)))
        rows.append(ring)
    for k in range(nz):
        for j in range(seg): bm.faces.new((rows[k][j], rows[k][(j + 1) % seg], rows[k + 1][(j + 1) % seg], rows[k + 1][j]))
    c = bm.verts.new((r * .1, -r * .1, hh + (0 if yikik else .8 + Rn.uniform(0, 1.5))))
    for j in range(seg): bm.faces.new((rows[-1][j], rows[-1][(j + 1) % seg], c))
    for v in rows[-1]: v.co.z += Rn.uniform(-1.2, .6)
    bm.faces.new(rows[0][::-1])
    boya(bm, ot_z=hh - 2.5 if not yikik else 99, o_=o_)
    o = K.mesh_obj(rt, ad + '_g', bm, ms[0])
    for m in ms[1:]: o.data.materials.append(m)
    for k in range(3):
        z0 = -6 + k * (hh + 6) / 3; rr = r * (1 - .38 * max(0, z0 + (hh + 6) / 6) / h) * .9
        K.cyl(rt, ad + '_c%d-colonly' % k, (0, 0, z0 + (hh + 6) / 6), rr, (hh + 6) / 3, None, segs=10)
    finish(rt, ad, views=((20, 6), (-70, 12), (100, 40)))


def raf(ad, seed):
    """yassi katmanli kaya sekisi 64 x 40: ust yuz hafif egik, kirik kenarlar, iki kademe; dalga tarafi (+y) alcak ve islak"""
    K.reset(); rt = K.root(ad); ms = mats(); o_ = V((seed, 5, 1)); bm = bmesh.new(); N = 48; M = 30; G = {}
    for i in range(N + 1):
        for j in range(M + 1):
            x = -32 + 64 * i / N; y = -20 + 40 * j / M
            kenar = max(abs(x) / 32, abs(y) / 20); e = 1 - kenar
            z = 2.2 - .04 * y + (1.2 if (x + 6 * noise.noise(V((y * .05, 1, seed)))) < -6 else 0) + .25 * noise.noise(V((x * .1, y * .1, seed)) + o_)
            if e < .12: z -= (1 - e / .12) * 5   # kenarlar asagi kirilir
            G[i, j] = bm.verts.new((x + .8 * noise.noise(V((x, y, 1)) * .2), y + .8 * noise.noise(V((x, y, 2)) * .2), z))
    for i in range(N):
        for j in range(M): bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]))
    boya(bm, islak=.5, tuz=.6, o_=o_)
    o = K.mesh_obj(rt, ad + '_g', bm, ms[0])
    for m in ms[1:]: o.data.materials.append(m)
    c = o.copy(); c.data = o.data.copy(); c.name = ad + '_g-colonly'; bpy.context.scene.collection.objects.link(c); c.parent = rt
    finish(rt, ad, views=((20, 15), (-60, 25)))


def yar(ad, seed):
    """kiyi yari 44 genis, 26 yuksek, on yuz -y (denize); yatay tabakalar, altta dalga oyugu; tepe ot"""
    K.reset(); rt = K.root(ad); ms = mats(); o_ = V((seed, 2, 7)); bm = bmesh.new(); N, M = 44, 40; G = {}
    for i in range(N + 1):
        for k in range(M + 1):
            x = -22 + 44 * i / N; zt = 26 + 3 * noise.noise(V((x * .07, 4, seed))) - 14 * max(0, abs(x) / 22 - .6) / .4; z = -4 + (zt + 4) * k / M; t = (z / 2.6) % 1.
            y = -(1 - abs(x) / 22) ** .3 * 2 + 3.5 * noise.noise(V((x * .05, 0, seed + 3))) + .9 * (1 - t) ** 3 + 1.2 * noise.noise(V((x * .08, z * .08, seed)) + o_)
            if z < 3: y += 2.5 * (1 - z / 3) * (1 - (abs(x) / 22) ** 2)   # dalga oyugu (ice)
            G[i, k] = bm.verts.new((x, y, z))
    for i in range(N):
        for k in range(M): bm.faces.new((G[i, k], G[i + 1, k], G[i + 1, k + 1], G[i, k + 1]))
    # tepe ve arka: ust kenardan geriye duz ot yuzu
    B = [bm.verts.new((G[i, M].co.x, 18., G[i, M].co.z)) for i in range(N + 1)]
    for i in range(N): bm.faces.new((G[i, M], G[i + 1, M], B[i + 1], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.calc_center_median().y > 0 and f.normal.y < 0: pass
    boya(bm, islak=1.8, tuz=1.0, ot_z=10, o_=o_)
    o = K.mesh_obj(rt, ad + '_g', bm, ms[0])
    for m in ms[1:]: o.data.materials.append(m)
    K.box(rt, ad + '-colonly', (0, 9, 11), (44, 18, 30), None)
    finish(rt, ad, views=((0, 8), (-40, 14), (30, 40)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE == ad
    if J('cw_sutun_a'): sutun('cw_sutun_a', 1, 9., 30.)
    if J('cw_sutun_b'): sutun('cw_sutun_b', 2, 6.5, 20.)
    if J('cw_sutun_c'): sutun('cw_sutun_c', 3, 12., 42.)
    if J('cw_sutun_y'): sutun('cw_sutun_y', 4, 9., 30., yikik=True)
    if J('cw_raf'): raf('cw_raf', 5)
    if J('cw_yar'): yar('cw_yar', 6)
    print('CW_OK')
