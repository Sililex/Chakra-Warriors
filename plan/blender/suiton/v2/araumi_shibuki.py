# Araumi Shibuki v2 (Suiton rehberi kart 005): sopa darbesinden yükselen tek kırıcı dalga.
# dalga: kesit (koyu kalın etek, öne sarkan tepe, aşağı kıvrılan dudak) kılavuz eğri boyunca EŞİT aralıklı 40 kesitle süpürüldü
#   (genişlik 6 m, ortası önde hafif hilal; uçlarda alçalır). Kesit normalleri eğri teğetinden; ters dönme yok. Yükseklik 4.2 m.
#   R = yükseklik, G = köpük (tepe / dudak ve ön etek), A = çözülme (üstten). Oyunda gölgelendirici dudağı öne devirir.
# kabar: sopa ucunda dipten açılan sıçrama (öne eğik dar fıskiyeler), kir: kırılışta yere yayılan kalın yelpaze (ön kenar kıvrık, köpüklü).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(55)
# kesit (y ileri, z yukarı): kapalı döngü, saat yönü: arka taban → sırt → tepe → dudak ucu → dudak altı (içbükey yüz) → ön taban
PROF = cr([(-2.2, 0.0), (-1.4, 0.9), (-0.6, 2.2), (0.2, 3.5), (0.9, 4.15), (1.55, 4.1), (2.05, 3.6), (2.2, 3.0), (1.95, 2.75),
           (1.7, 3.15), (1.25, 3.3), (0.85, 2.8), (0.75, 1.9), (0.95, 0.9), (1.45, 0.25), (1.8, 0.0)], 40)
UZP = [0.0]
for a, b in zip(PROF[:-1], PROF[1:]):
    UZP.append(UZP[-1] + (b - a).length)
NX = 40
y = Y2()
idx = []
for i in range(NX + 1):
    u = i / NX
    x = (u - 0.5) * 6.0
    on = 0.5 * (1 - (x / 3.0) ** 2)                     # kılavuz eğri: ortası önde
    hs = (1 - abs(2 * u - 1) ** 5) ** 0.45              # uçlarda alçalır
    row = []
    for j, p in enumerate(PROF):
        h = p.y * hs
        yy = p.x * (0.75 + 0.25 * hs) + on
        n = noise.noise(Vector((x * 0.7, p.x * 0.8, p.y * 0.8)))
        hn = p.y / 4.15
        g = 0.0
        if p.y > 3.55 or (p.x > 1.3 and p.y > 2.6):
            g = 0.7 + 0.2 * n
        elif p.y < 0.35 and p.x > 1.0:
            g = 0.65
        a = max(0.03, 1.0 - 0.85 * hn)
        row.append(y.n((x, yy + 0.12 * n * hn, h + 0.1 * n * hn), hn, g, (i % 5) / 5, a, (hn, u)))
    idx.append(row)
m = len(PROF)
for i in range(NX):
    for j in range(m - 1):
        y.F.append((idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1]))
# yan kapaklar
for row, ters in ((idx[0], True), (idx[-1], False)):
    c = sum((y.V[k] for k in row), Vector()) / len(row)
    ci = y.n(c, 0.3, 0.3, 0.5, 0.8, (0.3, 0.0))
    for j in range(m - 1):
        f = (row[j], row[j + 1], ci)
        y.F.append(tuple(reversed(f)) if ters else f)
y.kur("dalga")

# kabar: sopa ucunda dipten açılan öne eğik dar fıskiyeler + taban halkası
random.seed(9)
kb = Y2()
for k in range(6):
    a = (k - 2.5) * 0.35
    boy = random.uniform(1.2, 2.2)
    yol = cr([(0, 0, 0), (math.sin(a) * 0.4, 0.3, boy * 0.5), (math.sin(a) * 0.9, 0.9, boy * 0.85), (math.sin(a) * 1.3, 1.6, boy)], 9)
    kb.ekle(serit_tup(yol, lambda u: (0.22 * (1 - u) ** 0.6 + 0.03, 0.14 * (1 - u) ** 0.6 + 0.03), m=7,
                      kanal=lambda u, j, p: (u, 0.8 if u > 0.65 else 0.15, 0.5, 1.0 - 0.8 * u)))
cem = [[Vector((math.cos(i / 16 * math.tau) * (0.6 + 0.12 * math.cos(j / 6 * math.tau)), math.sin(i / 16 * math.tau) * (0.6 + 0.12 * math.cos(j / 6 * math.tau)),
                0.1 + 0.12 * math.sin(j / 6 * math.tau))) for j in range(6)] for i in range(17)]
kb.ekle(halkali(cem, lambda i, j, p: (0.1, 0.7 if j in (1, 2) else 0.1, 0.4, 0.9), kapa_on=False, kapa_arka=False))
kb.kur("kabar")

# kir: kırılışta yere yayılan kalın yelpaze (70°, 4.5 m), ön kenarı kıvrık köpük
kr = Y2()
ki = []
for i in range(19):
    a = (i / 18 - 0.5) * math.radians(75)
    row = []
    for j in range(10):
        r = 0.4 + 4.3 * (j / 9) * (1 + 0.08 * math.sin(i * 1.7))
        q = j / 9
        h = 0.55 * math.sin(q * math.pi) ** 0.7 + (0.45 * (q - 0.8) / 0.2 if q > 0.8 else 0.0)
        row.append(kr.n((math.sin(a) * r, math.cos(a) * r, h), q, 0.85 if q > 0.78 else (0.3 if q < 0.15 else 0.0), 0.5, 1.0 - 0.75 * q, (q, i / 18)))
    ki.append(row)
for i in range(18):
    for j in range(9):
        kr.F.append((ki[i][j], ki[i][j + 1], ki[i + 1][j + 1], ki[i + 1][j]))
# alt yüz (kalınlık)
alt = []
for i in range(19):
    a = (i / 18 - 0.5) * math.radians(75)
    alt.append([kr.n((math.sin(a) * (0.4 + 4.3 * j / 9 * (1 + 0.08 * math.sin(i * 1.7))), math.cos(a) * (0.4 + 4.3 * j / 9 * (1 + 0.08 * math.sin(i * 1.7))), 0.02),
                     j / 9, 0.0, 0.5, 1.0 - 0.75 * j / 9, (j / 9, i / 18)) for j in range(10)])
for i in range(18):
    for j in range(9):
        kr.F.append((alt[i][j], alt[i + 1][j], alt[i + 1][j + 1], alt[i][j + 1]))
for i in range(18):
    kr.F.append((ki[i][9], alt[i][9], alt[i + 1][9], ki[i + 1][9]))
kr.kur("kir")

S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z * 0.8); a = math.atan2(z, x)
        sinir = 0.72 + 0.14 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 2.9)))
        n2 = noise.noise(Vector((x * 6, z * 6, 8.1)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.6 if r / sinir < 0.6 + 0.15 * n2 else 0.4]
disa_aktar("araumi_shibuki", {"islak": (S, px)})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    base = [v.co.copy() for v in ob["dalga"].data.vertices]
    ob["kabar"].location = (-5, -4, 0)
    ob["kir"].location = (6, 6, 0)

    def devir(dv, kb_):
        me = ob["dalga"].data
        for v, b in zip(me.vertices, base):
            hn = max(0.0, b.z / 4.15)
            v.co = Vector((b.x, b.y + dv * hn * hn * 2.5, (b.z - dv * hn ** 3 * 1.5) * kb_))
        me.update()

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)
        if t is None:
            devir(0.35, 1.0); ob["dalga"].location = (0, 0, 0)
            return
        k = t / 0.7
        ob["dalga"].location = (0, 11 * k - 3, 0)
        kb_ = 0.3 + 0.7 * math.sin(min(1.0, k * 1.6) * math.pi / 2)
        dv = max(0.0, (k - 0.55) / 0.45)
        devir(dv * dv, kb_)

    acilar = [("on", (1.0, 12.0, 3.0), (0, 0, 2.0), 35, None), ("yan", (12.0, 0.5, 2.6), (0, 0.5, 2.0), 35, None),
              ("omuz", (0.6, -9.0, 2.0), (0, 1, 2.0), 35, None), ("tepe", (0, 1, 22), (0, 1, 0), None, 18.0)]
    onizle_tam("araumi_shibuki", {"dalga": "W", "kabar": "W", "kir": "W"}, acilar, poz=poz,
               seridler=[("kosu", 0.1, ((14.0, 3.0, 3.0), (0, 3, 2.0), 30, None))], olcek=(0, -6.5, 0))
