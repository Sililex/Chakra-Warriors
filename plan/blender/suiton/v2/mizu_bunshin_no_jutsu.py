# Mizu Bunshin no Jutsu (Suiton rehberi kart 027, palet W): birikintiden dikilen insan boyunda su klonu.
# Parçalar (Blender +Y = klonun önü, +Z yukarı; boy 1.8 m):
#   izler : yerde açılan iki ayak izi birikintisi + aralarında ince bağ
#   beden : insan boyunda su kabuğu (iki bacak, gövde, yandaki kollar, baş) — R = yükseklik; A tepeden düşük (iner: baş önce çözülür,
#           kurulurken oyunda aşağıdan yukarı açılır)
#   yigin : dağılmada içe katlanan omuzlarla ayaklara çöken su kütlesi
#   yayil : ayaklardan yana açılan kalın dudaklı su yayılması
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "mizu_bunshin_no_jutsu"
basla(27)


def izler():
    y = Y()
    for s_ in (1, -1):
        def iz_fn(u, v, s_=s_):
            a = v * math.tau
            rx, ry = 0.13, 0.27
            r = u
            h = 0.04 * (1 - u * u) + 0.03 * math.exp(-((u - 0.85) / 0.1) ** 2)
            if u > 0.97:
                h = -0.02
            p = Vector((s_ * 0.16 + math.cos(a) * rx * r, 0.04 + math.sin(a) * ry * r * (1.0 + 0.2 * (math.sin(a) > 0)), h))
            return p, u, (0.7 if 0.78 < u < 0.92 else 0.0), 0.5, 1.0 - 0.6 * u
        y.ekle(yuzey(iz_fn, 6, 24, kutup=False))
    return y


izler().kur("izler")

# beden: parçalardan kurulan tek su kabuğu (alt bölüm birleşik görünür)
bd = Y()


def boy_a(z):
    return z / 1.8


def uzuv(yol_, r0, r1):
    t = tup(yol_, lambda u: (r0 + (r1 - r0) * u, r0 + (r1 - r0) * u), m=12, bas=1.0, ton=0.5)
    y = Y()
    y.V, y.F, y.B, y.UV = t.V, t.F, t.B, t.UV
    y.R = [boy_a(p.z) for p in t.V]
    y.G = [0.7 if p.z < 0.06 else 0.0 for p in t.V]
    y.A = [1.0 - 0.9 * boy_a(p.z) for p in t.V]
    return y


for s_ in (1, -1):
    bd.ekle(uzuv([Vector((s_ * 0.13, 0.02, 0.0)), Vector((s_ * 0.12, 0.0, 0.45)), Vector((s_ * 0.12, -0.01, 0.95))], 0.075, 0.11))
    bd.ekle(uzuv([Vector((s_ * 0.24, 0.0, 1.42)), Vector((s_ * 0.27, 0.0, 1.12)), Vector((s_ * 0.27, 0.04, 0.82))], 0.065, 0.05))


def govde_fn(u, v):
    a = v * math.tau
    z = 0.86 + 0.62 * u
    r = 0.16 + 0.05 * math.sin(u * math.pi) + 0.06 * u ** 3
    p = Vector((math.cos(a) * r * 1.25, math.sin(a) * r * 0.75, z))
    return p, boy_a(z), 0.0, 0.5, 1.0 - 0.9 * boy_a(z)


bd.ekle(yuzey(govde_fn, 10, 18))


def bas_fn(u, v):
    a = v * math.tau
    th = u * math.pi
    r = 0.12 * math.sin(th)
    z = 1.62 - 0.13 * math.cos(th)
    p = Vector((math.cos(a) * r, math.sin(a) * r * 1.05 + 0.01, z))
    # saç uçlarından son akan su: arkada iki sivri damla
    return p, boy_a(z), (0.68 if (u > 0.75 and math.sin(a) < -0.5) else 0.0), 0.5, 1.0 - 0.9 * boy_a(z)


bd.ekle(yuzey(bas_fn, 10, 16))
bd.ekle(uzuv([Vector((0, 0, 1.47)), Vector((0, 0, 1.53))], 0.06, 0.06))   # boyun
bd.kur("beden")


def yigin_fn(u, v):
    # çöken kütle: geniş taban, içe katlanan omuz sırtı, kısa
    a = v * math.tau
    z = 0.9 * u
    r = 0.55 * (1 - u) ** 0.7 + 0.12 * math.sin(u * math.pi) + 0.05
    r *= 1.0 + 0.12 * math.sin(a * 4 + u * 3)
    p = Vector((math.cos(a) * r * 1.2, math.sin(a) * r * 0.9, z))
    return p, u, (0.7 if u < 0.08 else 0.0), 0.5, 1.0 - 0.9 * u


yuzey(yigin_fn, 12, 24).kur("yigin")


def yayil_fn(u, v):
    a = v * math.tau
    r = 0.3 + 0.9 * u
    yan = 1.0 + 0.35 * abs(math.cos(a)) ** 2   # yana açılır
    h = 0.03 + 0.14 * math.exp(-((u - 0.85) / 0.1) ** 2) * (0.7 + 0.3 * math.sin(a * 6))
    if u > 0.97:
        h = -0.02
    p = Vector((math.cos(a) * r * yan, math.sin(a) * r, h))
    return p, u, (0.72 if 0.78 < u < 0.92 else 0.0), 0.5, 1.0 - 0.8 * u


yuzey(yayil_fn, 10, 40, kutup=False).kur("yayil")

disa_aktar(ID, dokular={"islak": iz_dokusu(48, 11.0)})

if onizle_mi():
    onizle(ID, "W", yerlesim={"izler": (-1.5, 0, 0), "yigin": (1.5, 0, 0), "yayil": (1.5, 2.2, 0)}, acilar=dort((0, 0.5, 0.9), 5, 4.5))
