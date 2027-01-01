"""Hakikat Selalesi (Shinjitsu no Taki, Ada Kaplumbaga'nin sirtinda). Kaynak: refs/places/hakikat_selalesi/FallsofTruth.png (anime),
Storm Rev sahnesi (_tmp/kopru/vid/hakikat.jpg) + wiki: "dibindeki platformda oturup yogunlasan kisi kendi zihnine gecer, selale aynaya
doner; selalenin arkasinda Kuyruklu Canavar Tapinagi".
Ortak tasarim: acik gri-bej iri bloklu kaya duvari (genis, iki omuzlu; ortada derin yarik), yuzeyinde asagi dallanan koyu zeytin kokler,
tepesi yosun; yariktan dar, dik, beyaz-mavi selale; dibinde yuvarlak havuz, ortasinda duz oturma tasi; selalenin arkasinda tapinak agzi
(koyu oyuk, tas cerceve). Cevrede kokleri yayilan dev agaclar (parselde).
Ciktilar: hs_selale (duvar + kokler + havuz + tas + tapinak agzi), hs_selale_y (yikik: duvarin bir omzu cokmus, moloz)
Selalenin akan suyu ayri: hs_su (saydam akan perde, UV kaydirma oyunda degil: dokuda uzun seritler) -> ayni glb icinde ayri malzeme"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
from mathutils import noise
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("HS_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)
GEN, YUK, KAL = 54., 30., 12.   # duvar genisligi, yuksekligi, kalinligi; on yuz -y (glTF +z)


def duvar_bm(seed, yikik=False):
    """on yuzu iç bukey (havuzu saran) yar duvari; ortada yarik (x=0, 7 m). u: x boyunca, v: yukseklik. iri bloklu kabartma (gurultu)"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); nx, nz = 54, 22; o = V((seed, 2, 5)); G = {}
    for i in range(nx + 1):
        x = -GEN / 2 + GEN * i / nx
        for k in range(nz + 1):
            z = YUK * k / nz
            omuz = YUK * (.82 + .18 * math.exp(-((abs(x) - 9) / 8) ** 2))   # yarigin iki yaninda yukselen omuzlar
            if yikik and x > 8: omuz *= .55 + .25 * noise.noise(V((x * .2, 0, seed)))
            zt = min(z, omuz) if k < nz else omuz
            zt = z * omuz / YUK
            yar = math.exp(-(x / 3.6) ** 2)   # yarik: ortada geriye cekilir
            blok = .9 * noise.noise(V((x * .18, zt * .18, seed))) + .45 * noise.noise(V((x * .5, zt * .5, seed + 3)))
            y = -(x / (GEN / 2)) ** 2 * 7 + blok + yar * 7.5 * min(1, zt / 4)   # ic bukey + yarik derinligi
            G[(i, k)] = bm.verts.new((x, y, zt))
    for i in range(nx):
        for k in range(nz):
            f = bm.faces.new((G[(i, k)], G[(i + 1, k)], G[(i + 1, k + 1)], G[(i, k + 1)]))
            for l, (a, b) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))): l[uvl].uv = (a * GEN / nx / 10, b * YUK / nz / 10)
    arka = {}
    for i in range(nx + 1):   # ust kapak ve arka yuz (kalinlik)
        v = G[(i, nz)]; arka[i] = bm.verts.new((v.co.x, v.co.y + KAL, v.co.z)); arka[(i, 0)] = bm.verts.new((v.co.x, v.co.y + KAL, 0))
    for i in range(nx):
        f = bm.faces.new((G[(i, nz)], G[(i + 1, nz)], arka[i + 1], arka[i])); f.material_index = 1
        for l in f.loops: l[uvl].uv = (l.vert.co.x / 8, l.vert.co.y / 8)
        bm.faces.new((arka[i], arka[i + 1], arka[(i + 1, 0)], arka[(i, 0)]))
    for i in (0, nx):   # yan kapaklar
        for k in range(nz):
            q = [G[(i, k)], G[(i, k + 1)], arka[i], arka[(i, 0)]] if k == nz - 1 else None
        col = [G[(i, k)] for k in range(nz + 1)] + [arka[i], arka[(i, 0)]]
        try: bm.faces.new(col if i == 0 else col[::-1])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:   # on yuz disindakilere dunya olcekli kutu UV
        n_ = f.normal
        if n_.y < -.5 and f.material_index == 0: continue
        for l in f.loops:
            p_ = l.vert.co; l[uvl].uv = (p_.y / 10, p_.z / 10) if abs(n_.x) > max(abs(n_.y), abs(n_.z)) else ((p_.x / 10, p_.z / 10) if abs(n_.y) > abs(n_.z) else (p_.x / 10, p_.y / 10))
    bm.normal_update()
    for f in bm.faces:   # ust kenardan sarkan yosun
        c = f.calc_center_median()
        if f.material_index == 0 and f.normal.z > .5: f.material_index = 1
    return bm


def kok(r, ad, m, seed, n=26, yikik=False):
    """duvar yuzunde asagi dallanan kokler: tepeden baslayan, yuzeyi izleyen ince egri tupler, yolda catallanir"""
    Rn = random.Random(seed); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    def tup(P, r0):
        seg = 5; rows = []
        for k, p in enumerate(P):
            rr = r0 * (1 - .6 * k / len(P))
            rows.append([bm.verts.new(p + V((math.cos(math.tau * j / seg) * rr, -abs(math.sin(math.tau * j / seg)) * rr * .2 - .15, math.sin(math.tau * j / seg) * rr))) for j in range(seg)])
        for k in range(len(rows) - 1):
            for j in range(seg):
                f = bm.faces.new((rows[k][j], rows[k][(j + 1) % seg], rows[k + 1][(j + 1) % seg], rows[k + 1][j]))
                for l, (u, v) in zip(f.loops, ((j / seg, k), ((j + 1) / seg, k), ((j + 1) / seg, k + 1), (j / seg, k + 1))): l[uvl].uv = (u, v * .3)
    def yuzey(x, z):   # duvar on yuzunun y'si (duvar_bm ile ayni ana bicim, kabartma yaklasik)
        zz = z; yar = math.exp(-(x / 3.6) ** 2)
        return -(x / (GEN / 2)) ** 2 * 7 + yar * 7.5 * min(1, zz / 4) - .35
    for i in range(n):
        x = Rn.uniform(-GEN / 2 + 3, GEN / 2 - 3)
        if abs(x) < 5: continue
        z = YUK * (.8 + .15 * math.exp(-((abs(x) - 9) / 8) ** 2)); P = []; dx = Rn.uniform(-.25, .25)
        while z > 0:
            P.append(V((x, yuzey(x, z), z))); z -= 1.1; x += dx + .5 * noise.noise(V((x * .3, z * .3, i))); dx *= .97
            if Rn.random() < .06 and len(P) > 3:   # catal
                Q = [P[-1].copy()]; qx, qz = x, z
                for _ in range(Rn.randint(4, 12)):
                    qz -= 1.1; qx += Rn.choice((-1, 1)) * .45
                    if qz < 0 or abs(qx) > GEN / 2 - 1: break
                    Q.append(V((qx, yuzey(qx, qz), qz)))
                if len(Q) > 2: tup(Q, .16)
        if len(P) > 2: tup(P, Rn.uniform(.22, .38))
    bm.normal_update(); return K.mesh_obj(r, ad + '_kok', bm, m, smooth=True)


def selale(ad, seed, yikik=False):
    K.reset(); r = K.root(ad)
    mk, my, mkk, mh, mt, mi, ms = T('hs_kaya'), T('hs_yosun'), T('hs_kok'), T('hs_havuz'), T('hs_tas'), T('hs_karanlik'), T('hs_su', two_sided=True)
    bm = duvar_bm(seed, yikik); o = K.mesh_obj(r, ad + '_duvar', bm, mk, smooth=False); o.data.materials.append(my)
    c = o.copy(); c.data = o.data.copy(); c.name = ad + '_duvar-colonly'
    for col in o.users_collection: col.objects.link(c)
    c.parent = r
    kok(r, ad, mkk, seed + 1, yikik=yikik)
    # tapinak agzi: yarigin dibinde, selalenin arkasinda koyu oyuk + tas cerceve
    K.box(r, ad + '_oyuk', (0, 7.6, 3.2), (5.2, .4, 6.4), mi)
    for sx in (-1, 1): K.box(r, ad + '_cerceve%d' % sx, (sx * 2.9, 7.0, 3.4), (.7, 1.0, 6.8), mt)
    K.box(r, ad + '_lento', (0, 7.0, 7.0), (7.0, 1.2, .8), mt)
    # havuz: duvarin onunde yuvarlak, tas kenarli; ortada oturma tasi (anime: selalenin dibindeki platform)
    hc = V((0, -9, 0))
    b2 = bmesh.new(); bmesh.ops.create_circle(b2, cap_ends=True, segments=48, radius=11.)
    for v in b2.verts: v.co += hc + V((0, 0, .25))
    uv2 = b2.loops.layers.uv.new('UVMap')
    for f in b2.faces:
        for l in f.loops: l[uv2].uv = (l.vert.co.x / 10, l.vert.co.y / 10)
    K.mesh_obj(r, ad + '_su_yuzey', b2, mh)
    Rn = random.Random(seed)
    for i in range(26):   # havuz kenari: yuvarlak taslar
        a = math.tau * i / 26; p = hc + V((math.cos(a) * 11.6, math.sin(a) * 11.6, .3))
        if math.sin(a) > .55: continue   # duvar tarafi acik
        s = Rn.uniform(.9, 1.7); b3 = K.cyl(r, ad + '_kt%d' % i, tuple(p), s, s * .7, mt, segs=8); b3.rotation_euler = (Rn.uniform(-.2, .2), Rn.uniform(-.2, .2), a)
    K.cyl(r, ad + '_oturma', (0, -6.5, .55), 2.6, .7, mt, segs=14, col=True)   # oturma tasi
    K.cyl(r, ad + '_havuz-colonly', (hc.x, hc.y, -.2), 11.8, .6, None, segs=16)
    # akan su perdesi: yarigin tepesinden havuza (dar, hafif one egik), ayri malzeme
    b4 = bmesh.new(); uv4 = b4.loops.layers.uv.new('UVMap'); G = []
    for k in range(13):
        t = k / 12; z = YUK * .95 * (1 - t); y = 3.6 - 1.2 * t - 1.6 * t * t; w = 3.0 + .6 * t
        G.append([b4.verts.new((sx * w, y, z)) for sx in (-1, 1)])
    for k in range(12):
        f = b4.faces.new((G[k][0], G[k][1], G[k + 1][1], G[k + 1][0]))
        for l, (u, v) in zip(f.loops, ((0, k / 12 * 3), (1, k / 12 * 3), (1, (k + 1) / 12 * 3), (0, (k + 1) / 12 * 3))): l[uv4].uv = (u, v)
    K.mesh_obj(r, ad + '_su', b4, ms)
    if yikik:
        for i in range(18):
            a = Rn.uniform(0, 3.1); d = Rn.uniform(14, 26); s = Rn.uniform(1.5, 4.5)
            b = K.box(r, ad + '_mol%d' % i, (math.cos(a) * d + 10, -math.sin(a) * d * .5, s * .35), (s, s * .8, s * .6), mk, col=(s > 3))
            b.rotation_euler = (Rn.uniform(-.4, .4), Rn.uniform(-.4, .4), Rn.uniform(0, 6.28))
    finish(r, ad, views=((-90, 8), (-50, 14), (-130, 30)))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE in ad
    if J('hs_selale_y'): selale('hs_selale_y', 5, True)
    if SADECE in ('', 'hs_selale'): selale('hs_selale', 5)
    print('HS_OK')
