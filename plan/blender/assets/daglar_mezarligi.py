"""Daglar Mezarligi (Sangaku no Hakaba). Kaynak: refs/places/daglar_mezarligi/Mountain_Graveyard.png (anime) + wiki: "Takigakure ile
Otogakure arasindaki karanin en kuzeyindeki dagllik bolge; sik orman, icinden dev yaratiklarin kemikleri yukselir; Otsutsuki kalintilarina
baglanan terk edilmis maden (Madara ve Obito'nun gizli usu)".
Ortak tasarim: ormandan egri yukselen dev fildisi kaburga / dis kemikleri (sivri uc, dipte yosun), aralarinda sarkan yesil sarmasik halatlari,
yariya gomulu delikli dev kafataslari (goz / burun oyuklari), uzakta sivri oker dag. Yikilabilir: kirik kaburga.
Ciktilar: dm_kaburga_a/_b/_c (tek egri kemik), dm_kafes (alti kaburgali kafes + sarmasiklar), dm_kafatasi_a/_b, dm_kaburga_y (kirik),
dm_maden (yamaca acilan maden agzi: ahsap cerceve + karanlik tunel)
blender -b --python daglar_mezarligi.py   (DM_SADECE=ad)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("DM_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)


def kemik_bm(bm, P, r0, r1, seed, seg=12, yosun_h=4.):
    """P: egri merkez noktalari (dipten uca); r0 dip, r1 uc yaricap; hafif yassi kesit, yuzey dalgasi. dip kismi yosun (mat 1)"""
    uvl = bm.loops.layers.uv.verify(); rows = []; n = len(P); o = V((seed, 1, 2))
    for k, p in enumerate(P):
        t = k / (n - 1); rr = r0 + (r1 - r0) * t ** .8
        d = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); a1 = d.cross(V((0, 0, 1))) if abs(d.z) < .95 else d.cross(V((1, 0, 0))); a1.normalize(); a2 = d.cross(a1)
        ring = []
        for j in range(seg):
            a = math.tau * j / seg; w = 1 + .06 * noise.noise(V((t * 6, a, seed)) + o)
            ring.append(bm.verts.new(p + (a1 * math.cos(a) * 1.0 + a2 * math.sin(a) * .82) * rr * w))
        rows.append(ring)
    tip = bm.verts.new(P[-1] + (P[-1] - P[-2]).normalized() * r1 * 3)
    for k in range(n - 1):
        for j in range(seg):
            f = bm.faces.new((rows[k][j], rows[k][(j + 1) % seg], rows[k + 1][(j + 1) % seg], rows[k + 1][j]))
            f.material_index = 1 if P[k].z < yosun_h + 1.5 * noise.noise(V((j, k, seed))) else 0
            for l, (u, v) in zip(f.loops, ((j / seg, k), ((j + 1) / seg, k), ((j + 1) / seg, k + 1), (j / seg, k + 1))): l[uvl].uv = (u * 2, v * .25)
    for j in range(seg): bm.faces.new((rows[-1][j], rows[-1][(j + 1) % seg], tip))
    return bm


def egri(L, kav, yon=(1, 0), egim=.25, n=24, dip=-3.):
    """yerden cikip yukselen, sonra one kivrilan kemik ekseni"""
    yx, yy = yon; P = []
    for k in range(n):
        t = k / (n - 1); s = t * L
        z = dip + s * math.sin(math.pi / 2 - kav * t * 1.4) * (1 - egim * t)
        h = s * math.cos(math.pi / 2 - kav * t * 1.4)
        P.append(V((yx * h, yy * h, z)))
    return P


def sarmasik(bm, A, B, seed, sark=6., r=.35):
    """iki nokta arasinda sarkan halat (katener)"""
    uvl = bm.loops.layers.uv.verify(); n = 16; seg = 6; rows = []
    for k in range(n + 1):
        t = k / n; p = A.lerp(B, t) - V((0, 0, sark * 4 * t * (1 - t))) + V((0, 0, .3 * noise.noise(V((t * 5, seed, 0)))))
        d = (B - A).normalized(); a1 = d.cross(V((0, 0, 1))).normalized(); a2 = d.cross(a1)
        rows.append([bm.verts.new(p + (a1 * math.cos(math.tau * j / seg) + a2 * math.sin(math.tau * j / seg)) * r) for j in range(seg)])
    n0 = len(bm.faces)
    for k in range(n):
        for j in range(seg):
            f = bm.faces.new((rows[k][j], rows[k][(j + 1) % seg], rows[k + 1][(j + 1) % seg], rows[k + 1][j])); f.material_index = 2
            for l, (u, v) in zip(f.loops, ((j / seg, k), ((j + 1) / seg, k), ((j + 1) / seg, k + 1), (j / seg, k + 1))): l[uvl].uv = (u, v * .3)
    # sarkan uclar
    for q in range(3):
        t = random.Random(seed + q).uniform(.25, .75); p = A.lerp(B, t) - V((0, 0, sark * 4 * t * (1 - t))); L_ = random.Random(seed * 3 + q).uniform(2, 6)
        prev = [bm.verts.new(p + V((math.cos(math.tau * j / 5) * .18, math.sin(math.tau * j / 5) * .18, 0))) for j in range(5)]
        nxt = [bm.verts.new(p + V((math.cos(math.tau * j / 5) * .08, math.sin(math.tau * j / 5) * .08, -L_))) for j in range(5)]
        for j in range(5): f = bm.faces.new((prev[j], prev[(j + 1) % 5], nxt[(j + 1) % 5], nxt[j])); f.material_index = 2
    return bm


def mats(): return [T('dm_kemik'), T('dm_yosun'), T('dm_sarmasik'), T('dm_karanlik')]


def kemik_col(r, ad, P, r0, r1, n=4):
    for k in range(n):
        i0 = int(k * (len(P) - 1) / n); i1 = int((k + 1) * (len(P) - 1) / n); a, b = P[i0], P[i1]; c = (a + b) / 2; d = b - a
        rr = (r0 + (r1 - r0) * ((i0 + i1) / 2 / len(P)) ** .8)
        cy = K.cyl(r, '%s_c%d-colonly' % (ad, k), tuple(c), rr, d.length, None, segs=8)
        cy.rotation_mode = 'QUATERNION'; cy.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized())


def kaburga(ad, seed, L, r0, kav, yikik=False):
    K.reset(); r = K.root(ad); ms = mats(); bm = bmesh.new()
    P = egri(L * (.55 if yikik else 1.), kav, (1, 0)); kemik_bm(bm, P, r0, r0 * (.45 if yikik else .12), seed)
    if yikik:   # kopan uc yerde
        Q = [V((L * .35 + 6 + k * L * .4 / 11, 3, r0 * .5 + .1 * k)) for k in range(12)]; kemik_bm(bm, Q, r0 * .42, r0 * .12, seed + 5, yosun_h=99)
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True)
    for m in ms[1:3]: o.data.materials.append(m)
    kemik_col(r, ad, P, r0, r0 * .12)
    finish(r, ad, views=((20, 8), (-70, 14), (100, 40)))


def kafes(ad, seed):
    """alti kaburga iki sira (karsilikli egilir, ucta birbirine yaklasir) + aralarinda sarkan sarmasik halatlar"""
    K.reset(); r = K.root(ad); ms = mats(); bm = bmesh.new(); Rn = random.Random(seed); uclar = []
    for i in range(6):
        for sx in (-1, 1):
            y = -20 + i * 8 + Rn.uniform(-1, 1); L = Rn.uniform(30, 42) * (1 - .1 * abs(i - 2.5) / 2.5); P = egri(L, Rn.uniform(.55, .75), (-sx, 0))
            P = [p + V((sx * 14, y, 0)) for p in P]; kemik_bm(bm, P, Rn.uniform(1.4, 1.9), .25, seed + i * 2 + (sx > 0)); uclar.append(P); kemik_col(r, ad + '_%d%d' % (i, sx > 0), P, 1.6, .3, 3)
    for k in range(14):   # sarmasiklar: komsu kemiklerin orta-ust noktalarini bagla
        a = Rn.choice(uclar); b = Rn.choice(uclar)
        if a is b: continue
        A = a[Rn.randint(10, 18)]; B = b[Rn.randint(10, 18)]
        if (A - B).length > 24: continue
        sarmasik(bm, A, B, seed + k, sark=Rn.uniform(2, 6), r=Rn.uniform(.25, .45))
    o = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True)
    for m in ms[1:3]: o.data.materials.append(m)
    finish(r, ad, views=((20, 10), (-70, 16), (100, 45)))


def kafatasi(ad, seed, s):
    """yariya gomulu dev kafatasi: yuvarlak kubbe, iki goz oyugu + burun oyugu (koyu ic), yosunlu"""
    K.reset(); r = K.root(ad); ms = mats(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.); o_ = V((seed, 3, 1))
    oyuk = [(V((.45, -.78, .25)), .42), (V((-.45, -.78, .25)), .42), (V((0, -.92, -.2)), .26), (V((.9, -.1, .1)), .3)]
    for v in bm.verts:
        p = v.co.copy(); d = 1 + .08 * noise.noise(p * 2 + o_)
        for c, rr in oyuk:
            q = (p - c).length
            if q < rr * 1.2: d -= .75 * (1 - q / (rr * 1.2)) ** 1.2
        v.co = V((p.x * s[0] * d, p.y * s[1] * d, p.z * s[2] * d))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, s[2] * .25)); bm.normal_update(); uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        c = f.calc_center_median(); cn = V((c.x / s[0], c.y / s[1], (c.z - s[2] * .25) / s[2]))
        f.material_index = 3 if any((cn - cc).length < rr * .75 for cc, rr in oyuk) else (1 if (f.normal.z > .7 and noise.noise(c * .12 + o_) > .15) or c.z < .8 else 0)
        for l in f.loops: l[uvl].uv = ((l.vert.co.x + l.vert.co.y) / 6, l.vert.co.z / 6)
    ob = K.mesh_obj(r, ad + '_g', bm, ms[0], smooth=True)
    for m in ms[1:]: ob.data.materials.append(m)
    K.cyl(r, ad + '-colonly', (0, 0, s[2] * .5), min(s[0], s[1]) * .85, s[2] * 1.5, None, segs=12)
    finish(r, ad, views=((-70, 12), (-30, 18), (60, 30)))


def maden(ad):
    """yamaca acilan maden agzi: kaya kutlesi icinde dikdortgen tunel, ahsap destek cerceveleri, raylar; ic karanlik"""
    K.reset(); r = K.root(ad); mk = T('dm_kaya'); ma = T('dm_ahsap'); mi = T('dm_karanlik')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.); o_ = V((7, 1, 1))
    for v in bm.verts:
        p = v.co.copy(); d = 1 + .2 * noise.noise(p * 1.5 + o_); v.co = V((p.x * 26 * d, p.y * 22 * d, max(p.z, -.2) * 18 * d))
    bm.normal_update(); uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops: l[uvl].uv = ((l.vert.co.x + l.vert.co.y) / 8, l.vert.co.z / 8)
    K.mesh_obj(r, ad + '_kaya', bm, mk, smooth=False)
    K.box(r, ad + '_kaya-colonly', (0, 4, 9), (46, 34, 18), None)
    # tunel agzi (on: -y): kayanin onune tasan koyu dikdortgen + ahsap cerceveler
    K.box(r, ad + '_agiz', (0, -19.5, 2.6), (5.4, 6, 5.2), mi)
    for k in range(3):
        y = -22.5 + k * 1.6
        for sx in (-1, 1): K.box(r, ad + '_dk%d%d' % (k, sx), (sx * 2.9, y, 2.6), (.45, .45, 5.4), ma)
        K.box(r, ad + '_ust%d' % k, (0, y, 5.5), (6.6, .5, .5), ma)
    for sx in (-1, 1): K.box(r, ad + '_ray%d' % sx, (sx * .8, -25, .08), (.12, 8, .12), ma)
    finish(r, ad, views=((-60, 10), (-100, 14)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE in ad
    if SADECE in ('', 'dm_kaburga_a'): kaburga('dm_kaburga_a', 1, 46., 3.4, .42)
    if J('dm_kaburga_b'): kaburga('dm_kaburga_b', 2, 34., 2.6, .55)
    if J('dm_kaburga_c'): kaburga('dm_kaburga_c', 3, 62., 4.2, .32)
    if J('dm_kaburga_y'): kaburga('dm_kaburga_y', 4, 44., 3.2, .42, yikik=True)
    if J('dm_kafes'): kafes('dm_kafes', 5)
    if J('dm_kafatasi_a'): kafatasi('dm_kafatasi_a', 6, (11., 13., 8.))
    if J('dm_kafatasi_b'): kafatasi('dm_kafatasi_b', 7, (7., 8.5, 5.))
    if J('dm_maden'): maden('dm_maden')
    print('DM_OK')
