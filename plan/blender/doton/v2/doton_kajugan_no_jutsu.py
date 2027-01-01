# Doton: Kajūgan no Jutsu v2 (Doton rehberi kart 007): temasla aşağı basan ağırlık (palet A; zemin T).
# Parçalar: tas_cizgi0-2 (yukarıdan inen ince, opak, sivri ağırlık çizgisi), tas_halka (inişte açılan basık zemin halkası: dışa itilmiş
# kırık toprak dudağı, ortası çökük), tas_iz (adımda kalan kısa basık iz), tas_kirinti0-1 (halkadan sıçrayan küçük topak).
# Kaya kabuğu / hayalî kaya yok. Çıkış: godot/data/fx_doton_kajugan_no_jutsu.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_kajugan_no_jutsu"
basla(71)
rnd = random.Random(71)

# ---------------------------------------------------------------- 1) ağırlık çizgileri: üç köşeli ince iğne (alt uç sivri, üst uç küt)
for v in range(3):
    d = Duz()
    L = [0.8, 1.0, 0.65][v]
    w = [0.035, 0.045, 0.03][v]
    tri = [Vector((w, 0)), Vector((-w * 0.5, w * 0.85)), Vector((-w * 0.5, -w * 0.85))]
    ust = [Vector((p.x, p.y, 0.0)) for p in tri]
    alt = [Vector((p.x * 0.55, p.y * 0.55, -L * 0.7)) for p in tri]
    loft_duz(d, [alt, ust], None, lambda p: 1.0, g_ana=0.2, b=v / 3, a=1.0, uc=None, alt_kapak=False)
    uc = Vector((0, 0, -L))
    for i in range(3):
        j = (i + 1) % 3
        d.yuz([alt[j], alt[i], uc], 0.2, v / 3, 1.0, lambda p: 1.0)
        d.yuz([alt[i], alt[j], uc], 0.2, v / 3, 1.0, lambda p: 1.0)   # iki yönlü (sarım güvencesi)
    d.kur("tas_cizgi%d" % v)

# ---------------------------------------------------------------- 2) basık halka: 10 dışa yatık kırık dudak parçası + çökük merkez levhası
h = Duz()
for i in range(10):
    a = i / 10 * math.tau + rnd.uniform(-0.12, 0.12)
    d = Duz()
    tas_topak(d, (0, 0, -0.08), (0.26, 0.16, 0.13), 300 + i, basik=0.55, rfn=lambda p: 0.05 if p.z < -0.03 else 1.0, g=0.35, b=i / 10, a=0.3 + 0.6 * (i % 4) / 3)
    d.donustur(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.radians(rnd.uniform(-35, -20)), 3, 'Y'), (math.cos(a) * 0.95, math.sin(a) * 0.95, 0))
    h.ekle(d)
# çökük merkez: koyu, ortası 5 cm aşağı (zeminin hemen üstünde kalır: kenar 0.015, merkez 0.005)
n = 12
mrk = Vector((0, 0, 0.005))
for i in range(n):
    a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
    p0 = Vector((math.cos(a0) * 0.85, math.sin(a0) * 0.85, 0.015)); p1 = Vector((math.cos(a1) * 0.85, math.sin(a1) * 0.85, 0.015))
    h.yuz([mrk, p0, p1], 0.1, 0.0, 0.6, lambda p: 0.05)
h.kur("tas_halka")

# ---------------------------------------------------------------- 3) adım izi: basık oval, kalkık kısa dudak
d = Duz()
m = 8
ic = [Vector((math.cos(k / m * math.tau) * 0.13, math.sin(k / m * math.tau) * 0.22, 0.004)) for k in range(m)]
dis = [Vector((math.cos(k / m * math.tau) * 0.2, math.sin(k / m * math.tau) * 0.3, 0.035)) for k in range(m)]
dd = [Vector((math.cos(k / m * math.tau) * 0.27, math.sin(k / m * math.tau) * 0.37, 0.0)) for k in range(m)]
d.yuz(ic, 0.1, 0.0, 0.5, lambda p: 0.05)
for k in range(m):
    j = (k + 1) % m
    d.yuz([ic[k], dis[k], dis[j], ic[j]], 0.3, 0.0, 0.5, lambda p: 0.6)
    d.yuz([dis[k], dd[k], dd[j], dis[j]], 0.85, 0.0, 0.5, lambda p: 1.0)
d.kur("tas_iz")

for v in range(2):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.08, 0.11][v], [0.06, 0.08][v], [0.07, 0.09][v]), 400 + v, rfn=lambda p: 1.0, g=0.45, a=0.5)
    d.kur("tas_kirinti%d" % v)

yol = disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"tas_cizgi": "A", "tas_": "T"})
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    for i, (x, y_, z) in enumerate([(-0.4, 0.3, 2.4), (0.35, -0.3, 2.1), (0.1, 0.45, 1.6)]):
        obs["tas_cizgi%d" % i].location = (x, y_, z)
    obs["tas_iz"].location = (0.0, -1.8, 0)
    obs["tas_kirinti0"].location = (1.4, 0.3, 0.1); obs["tas_kirinti1"].location = (-1.3, -0.5, 0.1)
    sahne_ek(True, insan=(0, 0))
    cam = render_ayar(1600, 900)
    isik_kur(False)
    for ad, loc, hd, persp in [("on", (0.5, 5.0, 1.8), (0, 0, 0.9), True), ("yan", (5.0, 0.3, 1.8), (0, 0, 0.9), True),
                                ("omuz", (0.6, -4.5, 2.0), (0, 0, 0.6), True), ("ust", (0, -0.5, 10), (0, -0.5, 0), False)]:
        kamera(cam, loc, hd, persp, olcek=4.5, lens=35.0)
        cek("BLENDER_%s_%s" % (ID, ad))
