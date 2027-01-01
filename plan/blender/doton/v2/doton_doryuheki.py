# Doton: Doryūheki v2 (Doton rehberi kart 002): üstüne çıkılabilen katmanlı toprak duvar (Kakashi'nin köpek kabartmalı duvarı).
# Çarpışma kutusu oyunda 12 x 7 x 2 m (taban 0, tepe 7): görsel aynı kutuya oturur; tepe DÜZ yürüyüş yüzeyi (z = 7), kenarları kırık pah.
# Parçalar: tas_duvar (üç tortu katmanı tek blok, ön yüzde yatay tortu sırtları, uçlarda kopmuş damarlar), tas_etek (eğimde ek taban),
# kopek0-1 (ön yüz kabartma köpek başları; 1 = ağzı açık), tas_moloz (iki yanda taban molozu), tas_cakil0-2 (tepeden dökülen çakıl).
# Ön yüz Blender +Y (oyunda -Z, düşmana bakar). Çıkış: godot/data/fx_doton_doryuheki.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_doryuheki"
basla(21)
rnd = random.Random(21)

# ---------------------------------------------------------------- 1) duvar gövdesi: üç tortu katmanı
KAT = [(-1.5, 2.4), (2.4, 4.7), (4.7, 7.0)]
duvar = Duz()
for ki, (z0, z1) in enumerate(KAT):
    # plan çokgeni (XY, CCW): ön (+Y) ve arka (-Y) kenarı katmana göre hafif öne / geri (yatay tortu sırtı), uçlar kırık
    on = 1.0 + [0.04, -0.03, 0.02][ki]
    ar = -1.0 - [0.02, 0.04, -0.02][ki]
    n = 13
    alt_ = []
    for i in range(n):          # arka kenar: -X -> +X
        x = -6.0 + 12.0 * i / (n - 1)
        alt_.append(Vector((x, ar + (rnd.uniform(-0.04, 0.03) if 0 < i < n - 1 else 0.0))))
    sag = [Vector((6.0 + rnd.uniform(-0.12, 0.02), ar * 0.45)), Vector((6.0 + rnd.uniform(-0.04, 0.06), on * 0.35))]
    ust_ = []
    for i in range(n):          # ön kenar: +X -> -X
        x = 6.0 - 12.0 * i / (n - 1)
        ust_.append(Vector((x, on + (rnd.uniform(-0.05, 0.03) if 0 < i < n - 1 else 0.0))))
    sol = [Vector((-6.0 - rnd.uniform(-0.12, 0.02), on * 0.4)), Vector((-6.0 - rnd.uniform(-0.04, 0.06), ar * 0.5))]
    poly = alt_ + sag + ust_ + sol
    son = ki == 2
    # tepe: düz 7.0; kenar pahı kırık (çentikler yalnız pah bandında: dış halkayı aşağı çeker, iç düz yüz 7.0'da kalır)
    centik = {}
    if son:
        for _ in range(6):
            centik[rnd.randrange(len(poly))] = rnd.uniform(0.06, 0.2)
    def egim(p, centik=centik, poly=poly, son=son):
        if not son:
            return 0.0
        for i, dz in centik.items():
            if (Vector(poly[i]) - Vector((p.x, p.y))).length < 1e-4:
                return -dz
        return 0.0
    rfn = (lambda p: 0.05 if p.z < 0.25 else 1.0)
    pah = 0.16 if son else 0.09
    if not son:
        prizma(duvar, poly, z0, z1, pah=pah, rfn=rfn, g_ana=0.3, g_pah=0.8, b=ki / 3.0, a=1.0, ust_g=0.35)
    else:
        # dış halka (z1 - pah) çentikli, iç düz yüz z1: prizma'nın egim'i iki halkaya da uygulanır; iç yüzü düz tutmak için elle
        ic = ofset(poly, pah)
        m = len(poly)
        for i in range(m):
            j = (i + 1) % m
            p, q = Vector(poly[i]), Vector(poly[j])
            zp, zq = z1 - pah + egim(p), z1 - pah + egim(q)
            duvar.yuz([Vector((p.x, p.y, z0)), Vector((q.x, q.y, z0)), Vector((q.x, q.y, zq)), Vector((p.x, p.y, zp))], 0.3, 1.0, 1.0, rfn)
            pi_, qi = Vector(ic[i]), Vector(ic[j])
            duvar.yuz([Vector((p.x, p.y, zp)), Vector((q.x, q.y, zq)), Vector((qi.x, qi.y, z1)), Vector((pi_.x, pi_.y, z1))], 0.85, 1.0, 1.0, rfn)
        duvar.yuz([Vector((p.x, p.y, z1)) for p in map(Vector, ic)], 0.45, 1.0, 1.0, rfn)
# uçlarda kopmuş damarlar: dikey kalın sırtlar (yan yüzden en çok 0.2 m taşar)
for sx in (-1, 1):
    for k in range(3):
        d = Duz()
        h = rnd.uniform(1.6, 2.6)
        tas_topak(d, (0, 0, 0), (0.22, 0.3, h * 0.5), 700 + k + (sx > 0) * 5, basik=0.9, g=0.55, b=0.3, rfn=lambda p: 1.0)
        d.donustur(Matrix.Rotation(rnd.uniform(-0.15, 0.15), 3, 'Y'), (sx * 6.02, rnd.uniform(-0.55, 0.55), rnd.uniform(0.3, 6.6 - h)))
        duvar.ekle(d)
duvar.kur("tas_duvar")

# ---------------------------------------------------------------- 2) eğim eteği (gerekirse tabanın altına)
et = Duz()
prizma(et, [Vector((-6, -1)), Vector((6, -1)), Vector((6, 1)), Vector((-6, 1))], -4.0, -1.3, pah=0.0, rfn=lambda p: 0.05, g_ana=0.3)
et.kur("tas_etek")


# ---------------------------------------------------------------- 3) köpek başı kabartması (yumuşak: bir kez bölünür)
def kure(y, mrk, rad, r, g, m=6, n=4):
    """küçük elipsoit (göz, burun) YapA içine"""
    hk = []
    for i in range(1, n):
        th = math.pi * i / n
        h = []
        for j in range(m):
            a = j / m * math.tau
            p = Vector((math.sin(th) * math.cos(a) * rad[0], math.sin(th) * math.sin(a) * rad[1], math.cos(th) * rad[2])) + Vector(mrk)
            h.append(y.nokta(p, r, g, 0.5, (i / n, j / m)))
        hk.append(h)
    ust = y.nokta(Vector(mrk) + Vector((0, 0, rad[2])), r, g, 0.5, (0, 0))
    alt = y.nokta(Vector(mrk) - Vector((0, 0, rad[2])), r, g, 0.5, (1, 0))
    for j in range(m):
        k = (j + 1) % m
        y.F.append((ust, hk[0][j], hk[0][k]))
        for i in range(len(hk) - 1):
            y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
        y.F.append((alt, hk[-1][k], hk[-1][j]))


def kopek(ad, agiz):
    """Kafatası (duvardan çıkan geniş kubbe) + öne uzayan dar burun + koyu göz çukurları + koyu burun ucu + kalkık kulaklar.
    Kabartma: arka yüz duvarın içinde (y < 0)."""
    y = YapA()
    m = 14
    # duvardan dışa (+Y) halkalar: (y, yarı en, yarı boy, aşağı kayma)
    kes = [(-0.05, 0.62, 0.6, 0.05), (0.2, 0.6, 0.56, 0.06), (0.4, 0.46, 0.42, 0.02), (0.52, 0.3, 0.26, -0.12),
           (0.75, 0.27, 0.22, -0.17), (0.98, 0.22, 0.17, -0.2), (1.1, 0.15, 0.11, -0.2)]
    hk = []
    for i, (yy, rx, rz, dz) in enumerate(kes):
        h = []
        for j in range(m):
            a = j / m * math.tau
            sx, sz = math.cos(a), math.sin(a)
            r = 1.0
            if i >= 3 and sz < -0.2 and agiz:
                r *= 0.8   # açık ağız: alt çene geri
            p = Vector((sx * rx * r, yy, sz * rz * r + dz))
            g = 0.8 if (sz > 0.35 and i >= 1) else (0.5 if sz > -0.3 else 0.25)   # alın ve burun sırtı ışık alır, çene koyu
            h.append(y.nokta(p, 1.0 if i > 0 else 0.0, g, 0.5, (i / 6, j / m)))
        hk.append(h)
    for i in range(len(hk) - 1):
        for j in range(m):
            y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][(j + 1) % m], hk[i][(j + 1) % m]))
    uc = y.nokta(Vector((0, 1.14, -0.2)), 1.0, 0.5, 0.5, (1, 0.5))
    for j in range(m):
        y.F.append((hk[-1][(j + 1) % m], hk[-1][j], uc))
    kure(y, (0, 1.1, -0.13), (0.11, 0.07, 0.08), 0.0, 0.2)            # burun ucu (koyu)
    for sx in (-1, 1):
        kure(y, (sx * 0.22, 0.47, 0.12), (0.09, 0.05, 0.065), 0.0, 0.2)   # göz çukuru (koyu)
        kure(y, (sx * 0.27, 0.45, 0.22), (0.13, 0.06, 0.04), 1.0, 0.9)   # kaş sırtı (ışık alır)
    if agiz:
        kure(y, (0, 0.8, -0.33), (0.18, 0.2, 0.05), 0.0, 0.2)            # açık ağız içi (koyu)
    # kulaklar: yukarı ve geriye kalkık kalın kama (iki yüzlü)
    for sx in (-1, 1):
        b0 = [Vector((sx * 0.25, 0.1, 0.5)), Vector((sx * 0.58, 0.06, 0.36)), Vector((sx * 0.45, 0.3, 0.45))]
        tip = Vector((sx * 0.6, 0.1, 1.08))
        ids = [y.nokta(p, 1.0, 0.5, 0.5, (0, 0)) for p in b0]
        it = y.nokta(tip, 1.0, 0.85, 0.5, (1, 1))
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):
            y.F.append((ids[a_], ids[b_], it))
            y.F.append((ids[b_], ids[a_], it))
    ob = y.kur(ad)
    return ob


kopek("kopek0", False)
kopek("kopek1", True)

# ---------------------------------------------------------------- 4) taban molozu: iki yanda gömülü kırık levhalar (en çok 0.3 m)
mz = Duz()
for sy in (-1, 1):
    x = -6.2
    i = 0
    while x < 6.2:
        w = rnd.uniform(0.6, 1.2)
        d = Duz()
        tas_topak(d, (0, 0, -0.12), (w * 0.45, rnd.uniform(0.22, 0.34), rnd.uniform(0.22, 0.34)), 800 + i + (sy > 0) * 40, basik=0.6,
                  rfn=lambda p: 0.05 if p.z < -0.02 else 1.0, g=0.35, b=0.6, a=0.4)
        d.donustur(Matrix.Rotation(rnd.uniform(-0.3, 0.3), 3, 'Z') @ Matrix.Rotation(sy * rnd.uniform(0.15, 0.4), 3, 'X'),
                   (x + w * 0.5, sy * rnd.uniform(1.3, 1.6), 0.0))
        mz.ekle(d)
        x += w
        i += 1
mz.kur("tas_moloz")

for v in range(3):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.09, 0.12, 0.07][v], [0.07, 0.08, 0.06][v], [0.08, 0.1, 0.07][v]), 900 + v, rfn=lambda p: 1.0, g=0.45, b=0.2, a=0.5)
    d.kur("tas_cakil%d" % v)

KOPEK = [(-4.2 + i * 2.8, 1.0, 3.6 + rnd.uniform(-0.2, 0.2), rnd.uniform(-0.12, 0.12)) for i in range(4)]
print("KOPEK", [(round(a, 2), round(b, 2), round(c, 2), round(dd, 3)) for a, b, c, dd in KOPEK])
yol = disa_aktar(ID, seviye=1)
print("UCGEN duvar", ucgen_say("tas_duvar"), "kopek", ucgen_say("kopek"), "toplam", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"tas_": "S", "kopek": "S"})
    for ad in ("kopek0", "kopek1", "tas_etek", "tas_cakil0", "tas_cakil1", "tas_cakil2"):
        bpy.data.objects[ad].hide_render = True
    kops = []
    for i, (x, y, z, rz) in enumerate(KOPEK):
        o = bpy.data.objects.new("_k%d" % i, bpy.data.objects["kopek%d" % (1 if i == 1 else 0)].data)
        bpy.context.scene.collection.objects.link(o)
        kops.append((o, Vector((x, y, z)), rz))
    duv = [bpy.data.objects["tas_duvar"], bpy.data.objects["tas_moloz"]]
    sahne_ek(True, insan=(0.6, -3.5))
    sahne_ek(False, insan=(-1.5, 8.0))
    # tepede duran oyuncu (yürüyüş yüzeyi sınaması)
    ust = sahne_ek(False, insan=(2.5, 0.0))
    for o in ust:
        o.location.z += 7.0

    def kur_t(t):
        # oyundaki tween: 0.5 sn TRANS_BACK / EASE_OUT, -7.5 m'den 0'a
        u = max(0.0, min(1.0, t / 0.5))
        c1, c3 = 1.70158, 2.70158
        e = 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
        dz = -7.5 * (1 - e)
        for o in duv:
            o.location.z = dz
        for o, p, rz in kops:
            o.location = p + Vector((0, 0, dz))
            o.rotation_euler = (0, rz, 0)
        for o in ust:
            o.hide_render = t < 0.6
    kur_t(5.0)
    cam = render_ayar(1600, 900)
    acilar = [
        ("on", (5.0, 17.0, 3.5), (0, 0, 3.2), True),
        ("yan", (17.0, 2.5, 4.0), (0, 0, 3.2), True),
        ("omuz", (1.3, -8.5, 2.2), (0, 0, 3.5), True),
        ("ust", (0, 0, 30), (0, 0, 0), False),
    ]
    for gece in (False, True):
        isik_kur(gece)
        for ad, loc, hd, persp in acilar:
            kamera(cam, loc, hd, persp, olcek=16.0, lens=30.0)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    isik_kur(False)
    yakin = lambda: kamera(cam, (9.0, 13.0, 4.0), (0, 0, 2.6), True, lens=26.0)
    kareler(ID, kur_t, 0.6, yakin, yavas=False, n=8)
    kareler(ID, kur_t, 0.6, yakin, yavas=True, n=16, sutun=8)
