# Suiton: Suijinchū v2 (Suiton rehberi kart 049): yukarı taşıyan geniş, köpüklü su sütunu (palet W).
# akim: yapandan hedefe yerde koşan alçak su dili (boy 1, Godot'ta mesafeye uzar); halka: merkeze kapanan zemin halkası (r 1);
# kubbe: ortası şişen alçak kubbe (r 1.6); sutun: ana sütun (r 1.3, 7 m, köpüklü akış çizgileri);
# yan: sütunu saran, yukarıdan geri akan 5 kalın perde (A tepede yüksek); tac: tepede açılan geniş taç;
# etek: taçtan aşağı dönen su eteği. Çıkış: godot/data/fx_suiton_suijinchu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(49)


def akim(u, v):
    # u: boy (0 kök → 1 uç), v: kesit (sol kıyı → tepe → sağ kıyı)
    s = v * math.pi
    w = 0.9 * (0.5 + 0.5 * u)
    x = -math.cos(s) * w
    z = math.sin(s) * (0.25 + 0.25 * u) * (1 + 0.2 * math.sin(u * 13))
    p = Vector((x, u, z))
    g = 0.8 if (0.4 < v < 0.6 and u > 0.6) or u > 0.93 else 0.0
    return p, u, g, 0.5, 1.0 - 0.8 * (1 - u)
yuzey(akim, 16, 10, kutup=False, acik_v=True).kur("akim")


def halka(u, v):
    a = v * math.tau
    s = u * math.pi
    rr = 1.0 + 0.16 * (0.5 - math.cos(s) * 0.5) + 0.04 * math.sin(a * 6)
    z = math.sin(s) * 0.25 * (1 + 0.3 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.2))))
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z)), u, (0.85 if 0.35 < u < 0.65 else 0.0), 0.5, 1.0
yuzey(halka, 6, 40, kutup=False).kur("halka")


def kubbe(u, v):
    a = v * math.tau
    th = u * math.pi * 0.5
    r = 1.6 * math.sin(th) * (1 + 0.05 * math.sin(a * 5))
    z = 0.8 * math.cos(th)
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), u, (0.75 if u < 0.15 else 0.0), 0.5, 1.0
yuzey(kubbe, 8, 28, kutup=False).kur("kubbe")


def sutun(u, v):
    a = v * math.tau
    h = 7.0 * u
    r = 1.3 * (1.05 - 0.15 * u) * (1 + 0.1 * math.sin(a * 6 + u * 8) + 0.06 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 5))))
    if u < 0.08:
        r += (0.08 - u) / 0.08 * 0.6
    g = 0.8 if math.sin(a * 6 + u * 8) > 0.82 else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, g, 0.5, 1.0 - 0.6 * u
yuzey(sutun, 18, 30, kutup=False).kur("sutun")

yan = Y()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.15, 0.15)
    ga = random.uniform(0.6, 0.85)
    tep = random.uniform(4.2, 5.6)
    def perde(u, v, a0=a0, ga=ga, tep=tep, ev=random.random()):
        a = a0 + (v - 0.5) * ga
        z = tep * (1 - u)
        r = 1.45 + 0.35 * math.sin(u * math.pi * 0.8) + 0.6 * u ** 3 + 0.08 * math.sin(v * 8 + ev * 6)
        kenar = abs(v - 0.5) * 2
        g = 0.85 if (u < 0.08 or kenar > 0.82 or u > 0.92) else 0.0
        return Vector((math.cos(a) * r, math.sin(a) * r, max(z, 0.03))), u, g, ev, 1.0 - u
    yan.ekle(yuzey(perde, 12, 8, kutup=False, acik_v=True))
yan.kur("yan")


def tac(u, v):
    a = v * math.tau
    # u: iç (sütun tepesi) → dış uç; yukarı açılıp dışa sarkar
    r = 1.1 + 2.0 * u + 0.25 * math.sin(a * 7) * u
    z = 1.2 * math.sin(u * math.pi * 0.85) - 0.6 * u * u
    g = 0.85 if u > 0.7 else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), u, g, 0.5, 1.0 - 0.75 * u
yuzey(tac, 8, 40, kutup=False).kur("tac")


def etek(u, v):
    a = v * math.tau
    # u: 0 tepe (z 6.6, r 2.6) → 1 yer (r 4)
    r = 2.6 + 1.4 * u ** 1.5 + 0.18 * math.sin(a * 8 + u * 5)
    z = 6.6 * (1 - u)
    g = 0.85 if (math.sin(a * 8 + u * 5) > 0.75 or u > 0.92) else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, max(z, 0.03))), u, g, 0.5, 1.0 - u
yuzey(etek, 14, 36, kutup=False).kur("etek")

disa_aktar("suiton_suijinchu")
if "--onizle" in sys.argv:
    onizle_su("suiton_suijinchu", "W", yerlesim={"akim": (-9, -3, 0), "halka": (-7, 3, 0), "kubbe": (-7, 3, 0), "tac": (0, 0, 7), "etek": (9, 0, 0)},
              acilar=[("yan", (0.5, -30, 5), (0, 0, 3.5), 26.0), ("capraz", (-16, -16, 12), (0, 0, 3), 22.0)])
