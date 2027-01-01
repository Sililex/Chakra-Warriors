"""Ryuchi Magarasi (Ryuchido). Kaynak: refs/places/ryuchi/ryuchi.png (anime, Orochimaru girisi) + Storm magara sahnesi (_tmp/kopru/vid/snake.jpg)
+ wiki: "kirectasi, sulak alanlari da var; yilanlar yalniz bilerek gelenin bulmasina izin verir".
Ortak tasarim: kireçtasi bir cukurun (yukaridan isik giren) dibinde, sarmasik kapli PEMBE-KIZIL TUGLA yikik cephe: ortada buyuk yuvarlak
kemerli tunel (iceri), solda alcak kemerli ikinci agiz, sagda dar kemerli pencere, ustte iki kare pencere; cephe tepesi kirik.
Buyuk kemerin arkasi: karanlik yesil genis magara salonu (sarkit / dikit), zemin oyunun arazisi.
Ciktilar: ry_cephe (cephe + tunel + magara kubbesi, tek model), ry_dikit_a/_b (magara ici dikitler), ry_cephe_y (yikik: yalniz alt kat)
blender -b --python ryuchi.py   (RY_SADECE=ad)"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V
from mathutils import noise
import numpy as np
import asset_kit as K
from _cliff_kit import finish

SADECE = os.environ.get("RY_SADECE", "")
T = lambda ad, **k: K.mat_tex(ad, normal=False, **k)
GW, GH, TH = 46., 24., 3.   # cephe genislik, yukseklik, kalinlik (on yuz y = -TH, arka y = 0)
# aciklik: (x merkez, genislik, taban z, dikey kenar yuksekligi, tur) tur: 'gec' = icine gecilir, 'oy' = sig oyuk
ACIK = [(0., 12., 0., 10., 'gec'), (-15.5, 9., 0., 4.5, 'oy'), (14.5, 3.6, 6., 4., 'oy'), (-9., 4., 18.5, 3.5, 'kare'), (9., 4., 18.5, 3.5, 'kare')]


def ust_z(x):   # kirik cephe tepesi
    n = noise.noise(V((x * .12, 3.3, 0))); dip = max(0., noise.noise(V((x * .05, 7.7, 0))) - .2) * 10
    return GH + 1.6 * n - dip


def acik_z(a, x):
    """x'te bu acikligin ust siniri (None: x aciklikta degil)"""
    xc, w, z0, hv, tur = a
    if abs(x - xc) > w / 2 + 1e-6: return None
    if tur == 'kare': return z0 + hv
    r = w / 2; return z0 + hv + math.sqrt(max(0., r * r - (x - xc) ** 2))


def cephe_bm(bm, uvl, yikik=False):
    """kolon kolon: her x araliginda dolu z parcalarini on/arka yuz + acikliklarin ic yuzleri (kemer alti, yanlar, oyuk dibi)"""
    xs = set(np.round(np.arange(-GW / 2, GW / 2 + .01, .5), 3))
    for xc, w, *_ in ACIK: xs |= {round(xc - w / 2, 3), round(xc + w / 2, 3)}
    xs = sorted(xs); top = (lambda x: min(ust_z(x), 9.5 + 2 * noise.noise(V((x * .2, 1, 1))))) if yikik else ust_z
    oyuk = []   # (x0, x1, zlo0, zlo1, zhi0, zhi1, tur)
    def q(a, b, c, d, u0, u1, v0, v1, mi=0):
        f = bm.faces.new([bm.verts.new(p) for p in (a, b, c, d)]); f.material_index = mi
        for l, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): l[uvl].uv = uv
    for x0, x1 in zip(xs[:-1], xs[1:]):
        xm = (x0 + x1) / 2; t0, t1 = top(x0), top(x1); acs = [a for a in ACIK if abs(xm - a[0]) < a[1] / 2]
        # dolu parcalar: [0, top] eksi aciklik(lar)
        dil = [(lambda x: 0., lambda x: top(x))]
        for a in acs:
            if a[2] + 0.01 >= min(t0, t1): continue
            yeni = []
            for lo, hi in dil:
                yeni.append((lo, (lambda x, a=a: a[2]))); yeni.append(((lambda x, a=a: acik_z(a, x) if acik_z(a, x) is not None else a[2] + a[3]), hi))
            dil = yeni
            oyuk.append((x0, x1, a))
        for lo, hi in dil:
            l0, l1, h0, h1 = lo(x0), lo(x1), min(hi(x0), t0), min(hi(x1), t1)
            if h0 - l0 < .02 or h1 - l1 < .02: continue
            f = bm.faces.new([bm.verts.new(p) for p in ((x0, -TH, l0), (x1, -TH, l1), (x1, -TH, h1), (x0, -TH, h0))])
            for l, uv in zip(f.loops, ((x0, l0), (x1, l1), (x1, h1), (x0, h0))): l[uvl].uv = (uv[0] / 4, uv[1] / 4)
            f = bm.faces.new([bm.verts.new(p) for p in ((x1, 0, l1), (x0, 0, l0), (x0, 0, h0), (x1, 0, h1))])
            for l, uv in zip(f.loops, ((x1, l1), (x0, l0), (x0, h0), (x1, h1))): l[uvl].uv = (uv[0] / 4, uv[1] / 4)
            if hi(x0) >= t0 - 1e-6:   # tepe yuzu (yosunlu)
                q((x0, -TH, h0), (x1, -TH, h1), (x1, 0, h1), (x0, 0, h0), x0 / 4, x1 / 4, 0, TH / 4, 1)
            if l0 > .01:   # aciklik ust siniri (kemer alti) / pencere ici
                q((x0, 0, l0), (x1, 0, l1), (x1, -TH, l1), (x0, -TH, l0), x0 / 4, x1 / 4, 0, TH / 4)
    # aciklik yanlari ve oyuk diplerini kapat
    for xc, w, z0, hv, tur in ACIK:
        zt = z0 + hv
        for sx in (-1, 1):
            x = xc + sx * w / 2; a = (x, -TH, z0); b = (x, 0, z0); c = (x, 0, zt); d = (x, -TH, zt)
            f = bm.faces.new([bm.verts.new(p) for p in ((a, b, c, d) if sx > 0 else (b, a, d, c))])
            for l, p in zip(f.loops, ((a, b, c, d) if sx > 0 else (b, a, d, c))): l[uvl].uv = (p[1] / 4, p[2] / 4)
        if tur != 'gec':   # sig oyuk: arka yuzu karanlik, alt esigi
            n = 24
            for k in range(n):
                xa = xc - w / 2 + w * k / n; xb = xc - w / 2 + w * (k + 1) / n
                za, zb = acik_z((xc, w, z0, hv, tur), xa), acik_z((xc, w, z0, hv, tur), xb)
                f = bm.faces.new([bm.verts.new(p) for p in ((xa, -.9, z0), (xb, -.9, z0), (xb, -.9, zb), (xa, -.9, za))]); f.material_index = 2
                for l in f.loops: l[uvl].uv = (l.vert.co.x / 4, l.vert.co.z / 4)
            if z0 > .1:
                f = bm.faces.new([bm.verts.new(p) for p in ((xc - w / 2, -TH, z0), (xc + w / 2, -TH, z0), (xc + w / 2, 0, z0), (xc - w / 2, 0, z0))])
                for l in f.loops: l[uvl].uv = (l.vert.co.x / 4, l.vert.co.y / 4)
    # uclar
    for x in (-GW / 2, GW / 2):
        t = top(x); f = bm.faces.new([bm.verts.new(p) for p in (((x, 0, 0), (x, -TH, 0), (x, -TH, t), (x, 0, t)) if x < 0 else ((x, -TH, 0), (x, 0, 0), (x, 0, t), (x, -TH, t)))])
        for l in f.loops: l[uvl].uv = (l.vert.co.y / 4, l.vert.co.z / 4)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001)


def kaya_kabuk(bm, uvl, c, R, H, seed, ic, mi, delik=None):
    """yarim kure kabuk (ic=True: normaller ice, magara ici). delik: (x, z) on agiz yarim genislik / yukseklik (y- yonunde)"""
    t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=40, v_segments=20, radius=1.); o_ = V((seed, 2, 5))
    for v in list(t.verts):
        if v.co.z < -.05: t.verts.remove(v)
    for v in t.verts:
        p = v.co.copy(); d = 1 + .12 * noise.noise(p * 2.2 + o_) + .05 * noise.noise(p * 7 + o_)
        v.co = V((c[0] + p.x * R * d, c[1] + p.y * R * d, max(0., p.z) * H * d - (1.5 if p.z < .05 else 0)))
    if delik:
        # agiz: kabuk once deligin kenarlarindan kesilir, sonra icteki yuzler silinir (2026-12-24: yalniz tamami icerde kalan yuzler siliniyordu,
        # 6,5 m'lik dis kabuk yuzu delige sigmadigi icin kemerin yarisi kaya duvarla kapali kaliyordu)
        dx, dz = delik
        for co, no in (((c[0] - dx, 0, 0), (1, 0, 0)), ((c[0] + dx, 0, 0), (1, 0, 0)), ((0, 0, dz), (0, 0, 1))):
            bmesh.ops.bisect_plane(t, geom=t.verts[:] + t.edges[:] + t.faces[:], plane_co=co, plane_no=no, dist=1e-4)
        def icerde(f): m = f.calc_center_median(); return abs(m.x - c[0]) < dx and m.z < dz and m.y < c[1]
        bmesh.ops.delete(t, geom=[f for f in t.faces if icerde(f)], context='FACES')
    if ic: bmesh.ops.reverse_faces(t, faces=t.faces)
    tu = t.loops.layers.uv.verify()
    for f in t.faces:
        for l in f.loops: l[tu].uv = ((l.vert.co.x + l.vert.co.y) / 8, l.vert.co.z / 8)
    me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); n0 = len(bm.faces)
    bm.from_mesh(me); bpy.data.meshes.remove(me)
    return n0


def sarmasik(r, ad, seed, mat_dal, mat_yap, yikik=False):
    """cephe tepesinden sarkan sarmasik: egri dallar + yaprak kartlari (iki yuzlu saydam)"""
    Rn = random.Random(seed); bd = bmesh.new(); by = bmesh.new(); uvd = bd.loops.layers.uv.verify(); uvy = by.loops.layers.uv.verify()
    for k in range(26):
        x = Rn.uniform(-GW / 2 + 1, GW / 2 - 1); z = (min(ust_z(x), 10) if yikik else ust_z(x)) - .2
        if any(abs(x - a[0]) < a[1] / 2 - .5 and a[4] == 'gec' for a in ACIK) and Rn.random() < .6: continue
        L = Rn.uniform(6, 20); p = V((x, -TH - .15, z)); prev = None
        for s in range(int(L / .6)):
            p = p + V((.25 * noise.noise(V((s * .3, k, seed))), 0, -.6))
            if p.z < .3: break
            ac = next((a for a in ACIK if acik_z(a, p.x) is not None and a[2] <= p.z <= acik_z(a, p.x)), None)
            if ac and ac[4] == 'gec': break
            ring = [bd.verts.new(p + V((math.cos(j * 2.1) * .06, math.sin(j * 2.1) * .06, 0))) for j in range(3)]
            if prev:
                for j in range(3): bd.faces.new((prev[j], prev[(j + 1) % 3], ring[(j + 1) % 3], ring[j]))
            prev = ring
            for _ in range(Rn.randint(2, 4)):   # yaprak kumesi karti
                c = p + V((Rn.uniform(-.7, .7), Rn.uniform(-.35, .05), Rn.uniform(-.5, .3))); s_ = Rn.uniform(.5, .9); a = Rn.uniform(0, 6.28)
                ex, ez = V((math.cos(a), 0, math.sin(a))) * s_, V((-math.sin(a), 0, math.cos(a))) * s_
                vs = [by.verts.new(c + e) for e in (-ex - ez, ex - ez, ex + ez, -ex + ez)]; f = by.faces.new(vs)
                for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvy].uv = uv
    for f in bd.faces:
        for l in f.loops: l[uvd].uv = (l.vert.co.x, l.vert.co.z / 3)
    K.mesh_obj(r, ad + '_dal', bd, mat_dal); K.mesh_obj(r, ad + '_yaprak', by, mat_yap)


def cephe(ad, yikik=False):
    K.reset(); r = K.root(ad); mt, my, mk, mm = T('ry_tugla'), T('ry_yosun'), T('ry_karanlik'), T('ry_magara')
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); cephe_bm(bm, uvl, yikik)
    o = K.mesh_obj(r, ad + '_cephe', bm, mt)
    for m in (my, mk): o.data.materials.append(m)
    sarmasik(r, ad, 5, T('ry_dal'), T('ry_yaprak', alpha=True, two_sided=True), yikik)
    # gecis tuneli (buyuk kemer -> salon): kemer kesitli, y 0..8
    xc, w, z0, hv, _ = ACIK[0]; bt = bmesh.new(); ut = bt.loops.layers.uv.verify(); n = 20
    prof = [(xc - w / 2, 0.)] + [(xc - w / 2, hv)] + [(xc - math.cos(math.pi * k / n) * w / 2, hv + math.sin(math.pi * k / n) * w / 2) for k in range(1, n)] + [(xc + w / 2, hv), (xc + w / 2, 0.)]
    for (xa, za), (xb, zb) in zip(prof[:-1], prof[1:]):
        f = bt.faces.new([bt.verts.new(p) for p in ((xa, 9, za), (xb, 9, zb), (xb, 0, zb), (xa, 0, za))])
        for l in f.loops: l[ut].uv = ((l.vert.co.x + l.vert.co.z) / 4, l.vert.co.y / 4)
    ob = K.mesh_obj(r, ad + '_tunel', bt, mm)
    if not yikik:
        # magara salonu: ic kabuk (normaller ice) + dis kaya kutlesi (cukur duvarina gomulur)
        bk = bmesh.new(); uk = bk.loops.layers.uv.verify()
        kaya_kabuk(bk, uk, (0, 36), 28., 22., 3, True, 0, delik=(w / 2 + 1, z0 + hv + w / 2 + 1))
        kaya_kabuk(bk, uk, (0, 46), 42., 34., 4, False, 0, delik=(w / 2 + .5, z0 + hv + w / 2 + .5))
        so = K.mesh_obj(r, ad + '_salon', bk, mm)
        c = so.copy(); c.data = so.data.copy(); c.name = ad + '_salon_g-colonly'; so.users_collection[0].objects.link(c); c.parent = r   # (disa aktarilan koleksiyona baglanmali) salonun duvari / tavani kati
        for i in range(14):   # tavandan sarkitlar
            Rn = random.Random(40 + i); a = Rn.uniform(0, 6.28); rr = Rn.uniform(4, 20); x, y = math.cos(a) * rr, 36 + math.sin(a) * rr
            h = 22 * math.sqrt(max(0, 1 - (rr / 28) ** 2)) - .5; L = Rn.uniform(2, 6)
            K.cyl(r, ad + '_sk%d' % i, (x, y, h - L / 2), Rn.uniform(.6, 1.2), L, mm, segs=7, r2=.05)
    # carpisma: cephe parcalari (gecis agzi bos)
    for x0, x1, z1 in ((-GW / 2, -6, GH), (6, GW / 2, GH)):
        K.box(r, ad + '_c%d-colonly' % int(x0), ((x0 + x1) / 2, -TH / 2, (z1 if not yikik else 10) / 2), (x1 - x0, TH, z1 if not yikik else 10), None)
    K.box(r, ad + '_cu-colonly', (0, -TH / 2, (16 + (GH if not yikik else 11)) / 2), (12, TH, (GH if not yikik else 11) - 16), None)
    for sx in (-1, 1): K.box(r, ad + '_ct%d-colonly' % sx, (sx * (w / 2 + .4), 4.5, 8), (.8, 9, 16), None)
    finish(r, ad, views=((0, 6), (-30, 14), (35, 35)))


def dikit(ad, seed, h):
    K.reset(); r = K.root(ad); mm = T('ry_magara'); Rn = random.Random(seed)
    for i in range(3):
        x, y = Rn.uniform(-1.5, 1.5), Rn.uniform(-1.5, 1.5); hh = h * Rn.uniform(.45, 1.)
        K.cyl(r, ad + '_%d' % i, (x, y, hh / 2 - .5), Rn.uniform(.7, 1.1) * h / 6, hh, mm, segs=8, r2=.08, col=(i == 0))
    finish(r, ad, views=((20, 10),))


if __name__ == '__main__':
    J = lambda ad: not SADECE or SADECE == ad
    if J('ry_cephe'): cephe('ry_cephe')
    if J('ry_cephe_y'): cephe('ry_cephe_y', yikik=True)
    if J('ry_dikit_a'): dikit('ry_dikit_a', 1, 7.)
    if J('ry_dikit_b'): dikit('ry_dikit_b', 2, 4.)
    print('RY_OK')
