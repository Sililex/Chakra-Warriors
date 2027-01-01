# Doton: Doryuusou v2 (Doton rehberi kart 001): yarılmış zeminden uzayan ince toprak mızrakları.
# Parçalar: tas_sap0-3 (koyu kökten açık gövdeye mızrak gövdesi, kırılma düzlemine kadar), tas_uc0-3 (açık renkli uç, kırılınca dibe düşer),
# tas_kok0-1 (yerinde kalan koyu kırık zemin yakası), tas_parca0-2 (dipte kalan iri kırık parçalar), tas_yarik0-1 (hedef hattındaki yarık).
# Hepsi sert taş: düz, geniş pah düzlemleri (bölünmez). Çıkış: godot/data/fx_doton_doryuusou.bin
# Çalıştır: blender -b -t 3 --python doton_doryuusou.py -- --onizle
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_doryuusou"
basla(11)

# ---------------------------------------------------------------- 1) mızrak gövdesi + ucu (4 değişke)
# kesit: yassı, beş köşeli bıçak kesiti; her köşe dikey pahla kesik (ışık alan ince sırt). Kökte koyu bant (R < 0.18, z < 0.3).
FR = []
for v in range(4):
    rnd = random.Random(300 + v)
    H = [2.7, 3.2, 3.6, 2.95][v]
    w = rnd.uniform(0.21, 0.26)       # yarı en
    th = w * rnd.uniform(0.55, 0.7)   # yarı kalınlık
    kes = [Vector((w, 0.0)), Vector((w * 0.25, th)), Vector((-w * 0.8, th * 0.7)), Vector((-w, -th * 0.1)), Vector((-w * 0.1, -th))]
    poly, pk = pah_kose(kes, 0.045)
    egri = Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.05, 0.05)))
    f = H * rnd.uniform(0.6, 0.66)    # kırılma yüksekliği
    FR.append(round(f, 3))
    zs = [-0.9, 0.0, 0.27, 0.33, H * 0.32, f]
    olc = [1.08, 1.0, 0.97, 0.96, 0.86, 0.74]
    don = [0.0, 0.0, 0.02, 0.03, 0.1, 0.2]
    def halka(z, o, dn):
        u = max(0.0, z) / H
        M = Matrix.Rotation(dn, 2)
        return [Vector((*(M @ (p * o) + egri * u * u * 2.0), z)) for p in poly]
    rfn = lambda p: 0.0 if p.z < 0.3 else 1.0
    sap = Duz()
    hk = [halka(z, o, dn) for z, o, dn in zip(zs, olc, don)]
    # kırılma düzlemi hafif eğik (kırık yüz)
    eg = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * 0.07
    hk[-1] = [Vector((p.x, p.y, p.z + eg.dot(Vector((p.x, p.y))) / max(w, 0.01))) for p in hk[-1]]
    loft_duz(sap, hk, pk, rfn, g_ana=0.34, g_pah=0.85, b=v / 4.0, a=1.0, uc=None, alt_kapak=True)
    sap.kur("tas_sap%d" % v)
    # uç: kırılma düzleminden sivri uca; kırık alt yüz koyu (R 0), yüzler açık (G 0.7)
    uc = Duz()
    alt = [Vector(p) for p in hk[-1]]
    h2 = halka(f + (H - f) * 0.38, 0.56, 0.26)
    tip = Vector((*(egri * 2.0 + Vector((w * 0.3, 0.0))), H))
    loft_duz(uc, [alt, h2], pk, lambda p: 1.0, g_ana=0.68, g_pah=0.92, b=v / 4.0, a=0.6, uc=tip, alt_kapak=False)
    uc.yuz(list(reversed(alt)), 0.2, v / 4.0, 0.6, lambda p: 0.05)
    uc.kur("tas_uc%d" % v)

# ---------------------------------------------------------------- 2) kök yakası: mızrağın çevresinde kalkık, koyu kırık zemin (yerinde kalır)
for v in range(2):
    rnd = random.Random(400 + v)
    d = Duz()
    n = 5 + v
    for i in range(n):
        a = i / n * math.tau + rnd.uniform(-0.2, 0.2)
        r0 = rnd.uniform(0.26, 0.34)
        # dışa yatık kalın kama: iç kenar yüksek (yırtılmış), dış kenar zemine gömülü
        L_ = rnd.uniform(0.32, 0.46); W = rnd.uniform(0.2, 0.3); T = rnd.uniform(0.16, 0.24)
        loc = Duz()
        tas_topak(loc, (0, 0, -0.12), (L_ * 0.5, W * 0.5, T), 410 + v * 10 + i, rfn=lambda p: 0.05 if p.z < 0.12 else 0.3, g=0.3, b=0.5, a=0.3)
        M = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.radians(rnd.uniform(18, 32)), 3, 'Y')
        loc.donustur(M, (math.cos(a) * (r0 + L_ * 0.35), math.sin(a) * (r0 + L_ * 0.35), 0.0))
        d.ekle(loc)
    d.kur("tas_kok%d" % v)

# ---------------------------------------------------------------- 3) dipte kalan iri kırık parçalar
for v in range(3):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.2, 0.16, 0.24][v], [0.13, 0.12, 0.15][v], [0.18, 0.14, 0.2][v]), 500 + v,
              rfn=lambda p: 1.0, g=0.4, b=0.2, a=0.5)
    d.kur("tas_parca%d" % v)

# ---------------------------------------------------------------- 4) yarık: hedef hattında V oluk (içi koyu, dudakları hafif kalkık)
for v in range(2):
    rnd = random.Random(600 + v)
    d = Duz()
    n = 9
    L_ = [1.9, 1.4][v]
    pts = []
    for i in range(n):
        u = i / (n - 1)
        y = -L_ / 2 + L_ * u
        x = rnd.uniform(-0.07, 0.07) if 0 < i < n - 1 else 0.0
        wdt = (0.03 + 0.11 * math.sin(u * math.pi) ** 0.7) * rnd.uniform(0.85, 1.15)
        pts.append((Vector((x, y)), wdt))
    for i in range(n - 1):
        (p0, w0), (p1, w1) = pts[i], pts[i + 1]
        for s in (-1, 1):
            o0 = Vector((p0.x + s * w0, p0.y, 0.035 * (w0 > 0.05))); o1 = Vector((p1.x + s * w1, p1.y, 0.035 * (w1 > 0.05)))
            d0 = Vector((p0.x, p0.y, -0.22 * min(1, w0 * 9))); d1 = Vector((p1.x, p1.y, -0.22 * min(1, w1 * 9)))
            e0 = Vector((p0.x + s * (w0 + 0.1), p0.y, -0.01)); e1 = Vector((p1.x + s * (w1 + 0.1), p1.y, -0.01))
            if s > 0:
                d.yuz([d0, o0, o1, d1], 0.1, 0.0, 1.0, lambda p: 0.0)
                d.yuz([o0, e0, e1, o1], 0.9, 0.0, 1.0, lambda p: 1.0)
            else:
                d.yuz([d0, d1, o1, o0], 0.1, 0.0, 1.0, lambda p: 0.0)
                d.yuz([o0, o1, e1, e0], 0.9, 0.0, 1.0, lambda p: 1.0)
    d.kur("tas_yarik%d" % v)

print("KIRILMA", FR)
yol = disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

# ---------------------------------------------------------------- önizleme (oyundaki dizilişin kopyası: 8 grup x 3 mızrak hedef hattında)
if "--onizle" in sys.argv:
    kaynak = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    malzeme_ver({"tas_": "T"})
    for o in kaynak:
        o.hide_render = True
    sahne_ek(True, insan=(0, 0))
    hedef = sahne_ek(False, insan=(0.4, 11.0))
    rnd = random.Random(5)
    grup = []
    for k in range(8):
        p = Vector((0, 2.0 + k * 1.8, 0))
        yr = bpy.data.objects["tas_yarik%d" % (k % 2)].data
        yo = bpy.data.objects.new("_y%d" % k, yr); bpy.context.scene.collection.objects.link(yo)
        yo.location = p; yo.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
        for s in range(3):
            v = (k * 3 + s) % 4
            q = p + Vector((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.4, 0.4), 0))
            lean = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(0.2, 0.45), 1.0)).normalized()
            rot = Vector((0, 0, 1)).rotation_difference(lean).to_matrix().to_4x4() @ Matrix.Rotation(rnd.uniform(0, math.tau), 4, 'Z')
            objs = []
            for ad in ("tas_sap%d" % v, "tas_uc%d" % v):
                o = bpy.data.objects.new("_" + ad + "_%d_%d" % (k, s), bpy.data.objects[ad].data)
                bpy.context.scene.collection.objects.link(o)
                objs.append(o)
            ko = bpy.data.objects.new("_kok_%d_%d" % (k, s), bpy.data.objects["tas_kok%d" % (s % 2)].data)
            bpy.context.scene.collection.objects.link(ko)
            ko.location = q; ko.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            H = [2.7, 3.2, 3.6, 2.95][v]
            grup.append((k, q, rot, objs, ko, H))

    def kur_t(t):
        for k, q, rot, objs, ko, H in grup:
            u = (t - k * 0.06) / 0.10
            u = max(0.0, min(1.0, u))
            e = 1 - (1 - u) ** 2
            for o in objs:
                o.matrix_world = Matrix.Translation(q - (rot.to_3x3() @ Vector((0, 0, 1))) * (H + 1.0) * (1 - e)) @ rot
            ko.scale = (1, 1, 0.15 + 0.85 * min(1.0, u * 2.5)) if t >= k * 0.06 else (1, 1, 0.001)
    kur_t(5.0)
    cam = render_ayar(1600, 900)
    acilar = [
        ("on", (3.0, 22.0, 2.2), (0, 8, 1.4), True),
        ("yan", (17.0, 8.0, 2.0), (0, 8, 1.3), True),
        ("omuz", (0.9, -3.6, 2.1), (0, 8, 1.2), True),
        ("ust", (0, 8.5, 30), (0, 8.5, 0), False),
    ]
    for gece in (False, True):
        isik_kur(gece)
        for ad, loc, hd, persp in acilar:
            kamera(cam, loc, hd, persp, olcek=19.0, lens=30.0)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    isik_kur(False)
    yakin = lambda: kamera(cam, (5.5, -1.5, 1.8), (0, 7, 1.0), True, lens=32.0)
    kareler(ID, kur_t, 0.6, yakin, yavas=False, n=8)
    kareler(ID, kur_t, 0.6, yakin, yavas=True, n=16, sutun=8)
