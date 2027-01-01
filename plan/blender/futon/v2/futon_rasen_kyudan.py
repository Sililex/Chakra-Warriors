# Fūton rehberi kart 057 · Fūton: Rasen Kyūdan — büyüyerek delip geçen rüzgâr çekirdeği (palet R).
# +Y = uçuş yönü. 1.0 ölçekte çekirdek çapı ~1 m (mermi yarıçapı 0.9).
#   cekirdek : küçük dolu chakra çekirdeği (bantlı)
#   lif      : üç ayrı eğik düzlemde dönen lif halkaları (her düzlemde iki hilal) — avuçta ve uçuşta ayrı eksenlerde döner
#   dis      : dış çizgiler: çekirdekten geriye açılan dört sarmal kol (uçuşta açılır)
#   iz       : uzunlamasına ince iz (iki uzun şerit, geriye 3.2 m, incelir)
#   yirtik   : her geçişte dış katmanın kısa yırtılması: halka üstünde beş tırtıklı parça (arkada tekrar kapanır)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_rasen_kyudan"
basla(57)

# cekirdek
y = Yap()
m, nn = 20, 12
hal = []
for i in range(nn + 1):
    th = i / nn * math.pi
    s = []
    for j in range(m):
        ph = j / m * math.tau
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        band = max(0.0, 1.0 - abs(d.dot(Vector((0.5, 0.3, 0.8)).normalized())) / 0.2)
        s.append(y.nokta(d * 0.22, 0.0, j / m, 0.5 + 0.45 * band, (j / m, i / nn)))
    hal.append(s)
for i in range(nn):
    for j in range(m):
        y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
kur(y, "cekirdek")

ls = []
for e_i, e in enumerate([Vector((0, 1, 0.25)).normalized(), Vector((1, 0, 0.5)).normalized(), Vector((-0.6, 0.3, 1)).normalized()]):
    x = e.cross(Vector((0, 0, 1)) if abs(e.z) < 0.9 else Vector((1, 0, 0))).normalized()
    z = e.cross(x).normalized()
    for q in range(2):
        yol = []
        for i in range(18):
            u = i / 17
            a = q * math.pi + e_i * 0.7 + u * 2.3
            rr = 0.42 + 0.06 * e_i
            yol.append((x * math.cos(a) + z * math.sin(a)) * rr)
        ls.append(serit(yol, lambda u: 0.13 * (1.0 - 0.7 * u) + 0.02, yon=lambda i, u, t, e=e: e, kal=0.02, G=1.0, B=(e_i * 2 + q) / 6,
                        A=lambda u: 1.0 - 0.5 * u, tek=True))
kur(birlestir(*ls), "lif")

ds = []
for q in range(4):
    yol = []
    for i in range(24):
        u = i / 23
        a = q * math.tau / 4 + u * 2.0
        r = 0.45 + 0.55 * u
        yol.append(Vector((math.cos(a) * r, -0.1 - 1.4 * u, math.sin(a) * r)))
    ds.append(serit(yol, lambda u: 0.12 * (1.0 - 0.6 * u) + 0.015, yon=lambda i, u, t, yol=yol: Vector((yol[i].x, 0, yol[i].z)).normalized(),
                    kal=0.015, G=1.0, B=q / 4, A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*ds), "dis")

zs = []
for s in (-1, 1):
    yol = [Vector((s * 0.12 * math.sin(u * 5), -0.3 - 3.2 * u, 0.08 * s * math.cos(u * 4))) for u in [k / 23 for k in range(24)]]
    zs.append(serit(yol, lambda u: 0.1 * (1.0 - 0.8 * u) + 0.01, yon=lambda i, u, t, s=s: Vector((1, 0, s * 0.6)), kal=0.01, G=1.0, B=0.5 + 0.2 * s, tek=False))
kur(birlestir(*zs), "iz")

ys = []
for q in range(5):
    a0 = q * math.tau / 5
    yol = []
    for i in range(10):
        u = i / 9
        a = a0 + u * 0.8
        r = 0.62 + 0.1 * (1 if i % 2 else -1) * (0.3 + u)
        yol.append(Vector((math.cos(a) * r, 0.15 * math.sin(u * 3.0), math.sin(a) * r)))
    ys.append(serit(yol, lambda u: 0.12 * (1.0 - 0.5 * u) + 0.02, yon=lambda i, u, t: Vector((0, 1, 0)), kal=0.015, G=1.0, B=q / 5,
                    A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*ys), "yirtik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    R3 = ["236AA3", "65CCED", "E0FCFF"]
    bpy.data.objects["yirtik"].location = (2.5, 0, 0)
    onizle3(ID, {"cekirdek": R3, "lif": R3, "dis": R3, "iz": R3, "yirtik": R3},
            [("yan", (-8, -0.8, 0), (0, -0.8, 0), 5.5), ("capraz", (-3, 3, 2.5), (0.5, -0.8, 0), 5.0), ("arka", (0, -9, 0.5), (0.8, 0, 0), 4.0)],
            zemin=-1.3, kutle_adlari=("cekirdek",))
