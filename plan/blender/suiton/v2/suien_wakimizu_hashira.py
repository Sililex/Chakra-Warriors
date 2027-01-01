# Suien: Wakimizu Hashira v2 (Suiton rehberi kart 108): ön uyarı halkalarını izleyen kademeli yeşil sütunlar. Palet G.
# Parçalar: uyari (zeminde kaynayan ince uyarı halkası, yarıçap 1 -> oyunda isabet yarıçapı), sutun (yerden fışkıran burgulu sütun,
# Ø 2.4 m, boy 7 m; A tepede düşük -> tepeden söner), tac (tepede dışa açılan içi boş taç), kok (sütun dibinde kabaran halka).
# Çıkış: godot/data/fx_suien_wakimizu_hashira.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(108)
H = 7.0


def uyari(u, v):
    a = v * math.tau
    r = 0.93 + 0.07 * u
    z = 0.04 + 0.05 * math.sin(u * math.pi) * (1 + 0.8 * max(0.0, math.sin(a * 14)))
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.5 + 0.35 * math.sin(a * 14), v, 1.0)
uy = yuzey(uyari, 2, 64, kapali_v=True)
# iç ince ikinci çizgi (kaynayan nokta halkası)
for k in range(7):
    a = k / 7 * math.tau
    p0 = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 0.03))
    uy.ekle(dondur_profil([(0.0, 0.03), (0.05, 0.05), (0.08, 0.02)], m=6, foam=lambda u, a: 0.8).donustur(kay=tuple(p0)))
uy.kur("uyari")


def sutun(u, v):
    z = u * H
    a = v * math.tau
    r = 1.2 * (1.0 - 0.18 * u) * (1.0 + 0.25 * (1 - u) ** 6) + 0.06 * math.sin(a * 3 + u * 11)
    r *= 1.0 + 0.05 * gn((math.cos(a) * 2, math.sin(a) * 2, u * 6), 1.0, 1)
    burgu = a + u * 2.4
    kp = 0.33 + 0.48 * math.sin(burgu * 4)
    kp = max(kp, 0.6 + (u - 0.9) * 3.0)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, kp, (v * 4) % 1.0, 1.0 - 0.95 * u)
yuzey(sutun, 18, 28, kapali_v=True).kur("sutun")


def tac(u, v):
    a = v * math.tau
    r = 0.95 + 1.3 * u ** 0.8
    dis = 1.0 + 0.12 * max(0.0, math.sin(a * 10)) * u
    z = H - 0.2 + 0.9 * math.sin(u * math.pi * 0.75) - 0.7 * u ** 3
    return (Vector((math.cos(a) * r * dis, math.sin(a) * r * dis, z)), u, 0.8 if u > 0.55 else 0.2, v, 1.0 - 0.75 * u)
yuzey(tac, 8, 40, kapali_v=True).kur("tac")


def kok(u, v):
    a = v * math.tau
    r = 1.1 + 0.8 * u
    z = 0.5 * math.sin(u * math.pi) * (1 + 0.3 * max(0.0, math.sin(a * 8)))
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.75 if u > 0.4 else 0.0, v, 1.0 - 0.6 * u)
yuzey(kok, 5, 36, kapali_v=True).kur("kok")

disa_aktar("suien_wakimizu_hashira", seviye=1)

if "--onizle" in sys.argv:
    bpy.data.objects["uyari"].location = (5, 0, 0)
    bpy.data.objects["uyari"].scale = (2.9, 2.9, 1)
    goster("suien_wakimizu_hashira", "sG", acilar=[("capraz", (12, -12, 9), (2.5, 0, 3), 14.0), ("yan", (0, -15, 3.5), (2.5, 0, 3.5), 12.0)])
