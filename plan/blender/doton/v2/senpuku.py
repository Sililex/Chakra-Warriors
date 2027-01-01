# Senpuku v2 (Doton rehberi kart 005): sessiz yer altı gizlenmesi (palet Y).
# Parçalar: tas_halka (diz kapanırken ayak çevresinde kalkan dar, kırık toprak halkası), tas_dudak (yarığın bir yarısı: D biçimli kalın
# toprak kapak; iki tanesi karşılıklı menteşede kapanır / çıkışta iki yana ayrılır), tas_parca0-2 (çıkışta savrulan toprak).
# Çıkış: godot/data/fx_senpuku.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "senpuku"
basla(51)
rnd = random.Random(51)

# ---------------------------------------------------------------- 1) dar halka: 9 kama, iç kenar kalkık
h = Duz()
for i in range(9):
    a = i / 9 * math.tau + rnd.uniform(-0.12, 0.12)
    d = Duz()
    tas_topak(d, (0, 0, -0.1), (0.16, 0.11, 0.14), 100 + i, basik=0.6, rfn=lambda p: 0.05 if p.z < -0.02 else 1.0, g=0.35, b=i / 9, a=0.3 + 0.5 * (i % 3) / 2)
    d.donustur(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.radians(-25), 3, 'Y'), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0))
    h.ekle(d)
h.kur("tas_halka")

# ---------------------------------------------------------------- 2) yarık dudağı: menteşe X = 0.75 (dış kenar), kapanınca düz kenar X = 0'da buluşur
d = Duz()
n = 9
poly = []
for i in range(n):
    a = -math.pi / 2 + math.pi * i / (n - 1)
    rr = 0.75 + rnd.uniform(-0.05, 0.05) * (0 < i < n - 1)
    poly.append(Vector((math.cos(a) * rr * 0.9, math.sin(a) * rr)))
# düz kırık iç kenar (x = 0) zikzak
zz = [Vector((rnd.uniform(-0.04, 0.04), 0.75 - 1.5 * k / 6)) for k in range(1, 6)]
poly = poly + zz
prizma(d, poly, -0.2, 0.04, pah=0.05, rfn=lambda p: 0.05 if p.z < -0.08 else 1.0, g_ana=0.35, g_pah=0.85, ust_g=0.4, alt_kapak=True)
d.kur("tas_dudak")

# ---------------------------------------------------------------- 3) çıkış parçaları
for v in range(3):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.22, 0.17, 0.28][v], [0.16, 0.14, 0.2][v], [0.14, 0.12, 0.16][v]), 200 + v, rfn=lambda p: 0.05 if p.z < 0.03 else 1.0, g=0.4, b=0.2, a=0.5)
    d.kur("tas_parca%d" % v)

yol = disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"tas_": "Y"})
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    obs["tas_halka"].location = (-1.8, 0, 0)
    o2 = bpy.data.objects.new("_dudak2", obs["tas_dudak"].data); bpy.context.scene.collection.objects.link(o2)
    obs["tas_dudak"].location = (1.2 + 0.15, 0, 0); obs["tas_dudak"].rotation_euler = (0, math.radians(-30), 0)
    o2.location = (1.2 - 0.15, 0, 0); o2.rotation_euler = (0, math.radians(30), math.pi)
    for v in range(3):
        obs["tas_parca%d" % v].location = (3.0 + v * 0.6, 0.8, 0.0)
    sahne_ek(True, insan=(-1.8, 0))
    cam = render_ayar(1600, 900)
    isik_kur(False)
    for ad, loc, hd, persp in [("on", (0.5, 6.0, 1.6), (0.5, 0, 0.4), True), ("yan", (6.5, 0.3, 1.6), (0.5, 0, 0.4), True),
                                ("omuz", (0.3, -5.0, 2.0), (0.5, 0, 0.3), True), ("ust", (0.5, 0, 12), (0.5, 0, 0), False)]:
        kamera(cam, loc, hd, persp, olcek=6.0, lens=35.0)
        cek("BLENDER_%s_%s" % (ID, ad))
