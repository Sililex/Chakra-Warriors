# Doton: Doryūdan v2 (Doton rehberi kart 031, palet D + mermi M): çamur havuzuna bağlı ejder başı.
# Eksen: +Y = başın baktığı yön (Godot -Z), +Z yukarı. Baş kökeni kafatasının ortası.
#   bas      : kafatası + uzun küt burun (üst çene). Kalın kaş çıkıntısı, kaşın altında koyu göz çukuru, burun ucunda koyu delikler;
#              ağız çizgisi altta düz. R: çukurlar / ağız içi 0. G: kaş ve burun sırtı.
#   cene     : küt alt çene (köken = menteşe; Godot'ta MENTESE noktasına konur, X ekseninde açılır).
#   tas_boynuz0..2 : kafanın arkasında geriye yatık sert dikenler; tas_dis0..3: üst çeneden sarkan kısa topraktan dişler.
#   boyun    : boyun halkası (kısa kalın silindir, sırtında omur plakası; uçları daralır, zincirde üst üste biner). +Y boyun yönü.
#   mermi    : ağır çamur topu (arkaya, -Y'ye uzayan kısa damla kuyruğu).  leke: yere yapışan yassı çamur lekesi (r 1.3).
#   yarik    : boynun çıktığı yarılmış zemin halkası (r 2.4, ortası koyu).  tas_kenar0..3: yarığın kenarında kalkık iri kesekler.
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_doryudan"
basla(31)
MENTESE = Vector((0.0, -0.15, -0.3))


def bas_fn(u, v):
    # u: 0 ense → 1 burun ucu; v: çevre (0 = sağ, 0.25 = üst)
    a = v * math.tau
    y = -0.85 + 2.45 * u
    if u < 0.12:
        r = 0.78 * math.sqrt(max(0.0, u / 0.12)) ** 0.8
    elif u < 0.4:
        r = 0.78 + 0.04 * math.sin((u - 0.12) / 0.28 * math.pi)
    else:
        w = (u - 0.4) / 0.6
        r = 0.78 - 0.4 * w ** 0.9
        if u > 0.94:
            r *= math.sqrt(max(0.0, (1.0 - u) / 0.06)) * 0.5 + 0.5 * (1 - (u - 0.94) / 0.06) ** 3 if u < 1.0 else 0.0
    ca, sa = math.cos(a), math.sin(a)
    rz = r * (0.85 if u < 0.45 else 0.62 + 0.23 * (1 - (u - 0.45) / 0.55))
    x = ca * r * 0.92
    z = sa * rz
    if sa < 0:
        z *= 0.55 if u > 0.4 else 0.8                                     # alt yüz düz (ağız çizgisi)
    kas = math.exp(-((u - 0.4) / 0.07) ** 2) * math.exp(-((abs(ca) - 0.55) / 0.3) ** 2) * max(0.0, sa)
    z += 0.2 * kas
    x += 0.08 * kas * (1 if ca > 0 else -1)
    goz = math.exp(-((u - 0.47) / 0.045) ** 2) * math.exp(-((abs(ca) - 0.8) / 0.12) ** 2) * (0.1 < sa < 0.75)
    x -= 0.1 * goz * (1 if ca > 0 else -1)
    burun = math.exp(-((u - 0.95) / 0.03) ** 2) * math.exp(-((abs(ca) - 0.35) / 0.15) ** 2) * (sa > 0.4)
    z -= 0.05 * burun
    n = noise.noise(Vector((x * 2, y * 2, z * 2 + 1.3)))
    x += 0.03 * n * ca
    z += 0.03 * n * sa
    R = 0.03 if (goz > 0.35 or burun > 0.4 or (sa < -0.85 and u > 0.45)) else 1.0
    G = 0.75 if (kas > 0.35 or (sa > 0.85 and u > 0.55)) else 0.35
    return (x, y, z), R, G, u, 1.0 - 0.6 * u


izgara("bas", 30, 24, bas_fn, kapali_v=True)


def cene_fn(u, v):
    a = v * math.tau
    y = 0.05 + 1.75 * u
    r = (0.5 - 0.22 * u) * math.sin(math.pi * min(1.0, 0.12 + u * 0.95)) ** 0.35
    ca, sa = math.cos(a), math.sin(a)
    x = ca * r
    z = sa * r * (0.35 if sa > 0 else 0.55) - 0.05
    R = 0.03 if sa > 0.6 else 1.0                                         # üst yüz: ağız içi koyu
    return (x, y + MENTESE.y, z), R, 0.7 if sa < -0.8 else 0.35, u, 1.0 - 0.5 * u


ob = izgara("cene", 18, 16, cene_fn, kapali_v=True)
for vx in ob.data.vertices:
    vx.co.y -= MENTESE.y      # köken menteşede

for i, (x, z, uz) in enumerate(((0.0, 0.62, 0.85), (0.34, 0.5, 0.7), (-0.34, 0.5, 0.7))):
    P = []
    for t, rr in ((0.0, 0.2), (0.5, 0.11), (1.0, 0.02)):
        for k in range(5):
            a = k / 5 * math.tau
            P.append(Vector((x + math.cos(a) * rr * 0.8 + t * x * 0.3, -0.35 - t * uz, z + 0.05 + t * 0.35 + math.sin(a) * rr * 0.6)))
    sert("tas_boynuz%d" % i, P, b=0.2 * i, sirt_esik=0.3)
for i, x in enumerate((-0.3, -0.12, 0.12, 0.3)):
    yy = 1.05 + 0.25 * abs(x)
    P = [Vector((x - 0.06, yy - 0.05, -0.38)), Vector((x + 0.06, yy - 0.05, -0.38)), Vector((x, yy + 0.07, -0.38)),
         Vector((x - 0.05, yy, -0.4)), Vector((x + 0.05, yy, -0.4)), Vector((x, yy, -0.62))]
    sert("tas_dis%d" % i, P, b=0.5)


def boyun_fn(u, v):
    a = v * math.tau
    y = -0.5 + 1.0 * u
    r = 0.8 * (0.82 + 0.18 * math.sin(math.pi * u))
    ca, sa = math.cos(a), math.sin(a)
    omur = math.exp(-((sa - 1.0) / 0.12) ** 2) * math.sin(math.pi * u) ** 0.6
    r += 0.22 * omur
    n = noise.noise(Vector((ca * 2, sa * 2, y * 2 + 4.0)))
    r *= 1.0 + 0.05 * n
    R = 1.0 if math.sin(math.pi * u) > 0.25 else 0.35
    G = 0.75 if omur > 0.5 else 0.35
    return (ca * r * 0.95, y, sa * r), R, G, u, 0.3 + 0.7 * u


izgara("boyun", 6, 20, boyun_fn, kapali_v=True)


def mermi_fn(u, v):
    a = v * math.tau
    el = (u - 0.5) * math.pi
    r = 0.45 * (1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, u * 3))))
    x = math.cos(el) * math.cos(a) * r
    z = math.cos(el) * math.sin(a) * r
    y = math.sin(el) * r
    if y < 0:
        y *= 1.0 + 0.9 * (-y / 0.45) ** 1.5            # arkada kısa damla kuyruğu
    return (x, y, z), 0.3 + 0.7 * u, 0.35, u, u


izgara("mermi", 12, 16, mermi_fn, kapali_v=True)


def leke_fn(u, v):
    a = v * math.tau
    k = 1.0 + 0.3 * max(0.0, math.sin(a * 5 + 0.7)) ** 3 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 7.0)))
    r = u * 1.3 * k
    dud = math.exp(-((u - 0.8) / 0.1) ** 2)
    z = 0.03 + 0.05 * dud + 0.02 * (1 - u) - 0.06 * max(0.0, (u - 0.95) / 0.05)
    return (math.cos(a) * r, math.sin(a) * r, z), 0.3 + 0.7 * dud, 0.3, v, 1.0 - 0.8 * u


izgara("leke", 8, 30, leke_fn, kapali_v=True)


def yarik_fn(u, v):
    a = v * math.tau
    k = 1.0 + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 9.0)))
    r = u * 2.4 * k
    dud = math.exp(-((u - 0.62) / 0.14) ** 2) * (0.8 + 0.5 * abs(math.sin(a * 3.5)))
    z = 0.32 * dud - 0.2 * math.exp(-(u / 0.45) ** 2) - 0.1 * max(0.0, (u - 0.92) / 0.08)
    R = 0.03 if u < 0.42 else (1.0 if dud > 0.4 else 0.55)
    return (math.cos(a) * r, math.sin(a) * r, z), R, 0.75 if dud > 0.8 else 0.3, v, 0.2 + 0.8 * (1 - u)


izgara("yarik", 10, 32, yarik_fn, kapali_v=True)
for i in range(4):
    sert("tas_kenar%d" % i, tas_nokta(0.45 - i * 0.06, 0.32, 0.26 - i * 0.03, n=11 + i, tohum=3.0 + i * 1.1, basik=0.6), b=i / 4)

disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"boyun": (0, -1.6, -0.3), "mermi": (2.2, 0.6, 0), "leke": (3.2, -1.8, -0.9), "yarik": (-3.4, -1.0, -0.9),
           "tas_kenar0": (-1.6, 1.2, -0.6), "tas_kenar1": (-2.2, 1.6, -0.6), "tas_kenar2": (-1.4, 2.0, -0.6), "tas_kenar3": (-2.6, 0.7, -0.6)}
    ob = bpy.data.objects["cene"]
    ob.location = MENTESE
    ob.rotation_euler = (math.radians(-20), 0, 0)
    onizle_d(ID, "dD", renkler={"mermi": "dM", "leke": "dM"}, camurlar=("mermi", "leke"), yerlesim=yer,
             acilar=dort_aci((0, 0.2, 0), 5.5, 6.5))
