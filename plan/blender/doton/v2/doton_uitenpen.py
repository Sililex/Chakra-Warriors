# Doton: Uitenpen v2 (Doton rehberi kart 050): burularak ilerleyen arazi dalgası.
# Parçalar: 3 çeşit çim örtülü toprak levhası (geniş pahlı düz yüzler, alt yüz koyu kök), levha üstündeki ot tutamları (levhayla aynı
# dönüşü izler), 2 çakıl. Oyunda her halkadaki levhalar eğik bir eksende sırayla dönüp tepe yapar, sonra eğik oturur.
# Eksen: Blender X = halka teğeti, +Y = dışa (Godot -Z), +Z yukarı. Levha merkezi orijinde. Çıkış: godot/data/fx_doton_uitenpen.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(50)
ID = "doton_uitenpen"
UST = 0.25   # levha üst yüzü (kutu yarı kalınlığı)

for i, (kes, t, eg) in enumerate([(5, 31, (0.03, -0.05)), (6, 32, (-0.04, 0.04)), (5, 33, (0.05, 0.02))]):
    bm = kaya_bm((2.4, 1.7, 0.5), kesik=kes, pah=0.05, tohum=t, alt_duz=False, kes_min=0.36, kes_max=0.46, egik=eg)
    kaya_nesne("levha%d" % i, bm)


def tutam(y, cx, cy, cz, n, boy, tohum):
    rng = random.Random(tohum)
    for b in range(n):
        a = rng.uniform(0, math.tau)
        ox, oy = math.cos(a) * rng.uniform(0.0, 0.06), math.sin(a) * rng.uniform(0.0, 0.06)
        h = boy * rng.uniform(0.7, 1.15)
        eg = rng.uniform(0.1, 0.45)
        w = 0.022
        base = Vector((cx + ox, cy + oy, cz - 0.03))
        uc = base + Vector((math.cos(a) * eg * h, math.sin(a) * eg * h, h))
        yan = Vector((-math.sin(a), math.cos(a), 0)) * w
        on = Vector((math.cos(a), math.sin(a), 0)) * w * 0.6
        s = len(y.V)
        for p, r in ((base - yan, 0.3), (base + yan, 0.3), (base - on, 0.3), (uc, 1.0)):
            y.nokta(p, r, 0.3 if r < 0.9 else 0.85, rng.random(), (0, r))
        y.F += [(s, s + 1, s + 3), (s + 1, s + 2, s + 3), (s + 2, s, s + 3), (s, s + 2, s + 1)]


for i in range(3):
    y = Yap()
    rng = random.Random(60 + i)
    for k in range(12):
        tutam(y, rng.uniform(-0.85, 0.85), rng.uniform(-0.5, 0.5), UST + 0.02, 6, rng.uniform(0.14, 0.24), 100 * i + k)
    ob = yap_nesne("sert_ot%d" % i, y)
    ob["sert"] = 1

for i, (b, t) in enumerate([((0.22, 0.18, 0.14), 41), ((0.3, 0.2, 0.16), 42)]):
    kaya_nesne("cakil%d" % i, kaya_bm(b, kesik=4, pah=0.02, tohum=t, alt_duz=False))

disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"levha0": ((0, 0, 0.6), (35, 0, 0)), "levha1": ((3, 0.5, 0.9), (70, 10, 0)), "levha2": ((-3, -0.4, 0.3), (15, -8, 0)),
           "sert_ot0": ((0, 0, 0.6), (35, 0, 0)), "sert_ot1": ((3, 0.5, 0.9), (70, 10, 0)), "sert_ot2": ((-3, -0.4, 0.3), (15, -8, 0)),
           "cakil0": ((1.5, -1.5, 0.1), (0, 0, 0)), "cakil1": ((-1.5, -1.5, 0.1), (0, 0, 0))}
    for ad, (p, r) in yer.items():
        o = bpy.data.objects[ad]
        o.location = p
        o.rotation_euler = tuple(math.radians(x) for x in r)
    onizle_d(ID, "T", acilar=[("on", (0, -9, 2.0), (0, 0, 0.5), 8.0), ("yan", (9, 0, 2), (0, 0, 0.5), 8.0),
                              ("omuz", (4, -5, 3.0), (0, 0, 0.5), -30), ("ust", (0, 0, 14), (0, 0, 0), 8.0)],
              renkler={"sert_ot0": ["9DBB5E", "5F7F38", "33472A"], "sert_ot1": ["9DBB5E", "5F7F38", "33472A"], "sert_ot2": ["9DBB5E", "5F7F38", "33472A"]})
