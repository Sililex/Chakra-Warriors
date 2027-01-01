# Suiton: Mizukagami no Jutsu v2 (Suiton rehberi kart 048): yansımasından çıkan teknik kopyası (palet W).
# ayna: dik, hafif çukur sakin su diski (r 1.1, yüzü +Y = Godot -Z; A kenarda düşük → kenardan dalgaya kırılır); halka: dalgalı, köpüklü dudak;
# bag: aynayla kopya arasında gerilip ortadan kopan su bağı (1 m); cokus: kopyanın çöken su gövdesi (1.8 m, A tepede düşük);
# vurus: kopyanın darbesindeki keskin hilal sıçrama; leke: yerde kalan ıslaklık. Çıkış: godot/data/fx_suiton_mizukagami_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(48)


def ayna(u, v):
    a = v * math.tau
    r = 1.1 * max(u, 0.02)
    p = Vector((math.cos(a) * r, -0.08 * (1 - u * u), math.sin(a) * r))   # hafif çukur
    g = 0.7 if (u > 0.55 and math.sin(a + 0.7) > 0.93) else 0.0           # tek ince parıltı yayı
    return p, u, g, 0.5, 1.0 - 0.75 * u
yuzey(ayna, 8, 36, kutup=False).kur("ayna")


def halka(u, v):
    a = v * math.tau
    s = u * math.tau
    rr = 1.12 + 0.07 * math.cos(s) + 0.03 * math.sin(a * 9)
    y = 0.07 * math.sin(s) * 1.4
    p = Vector((math.cos(a) * rr, y, math.sin(a) * rr))
    g = 0.85 if math.sin(s) > 0.3 else 0.0
    return p, u, g, 0.5, 0.6 + 0.4 * abs(math.sin(a * 3))
yuzey(halka, 8, 48, kutup=False).kur("halka")


def bag(u, v):
    a = v * math.tau
    y = 1.0 * u
    r = 0.018 + 0.05 * (abs(u - 0.5) * 2) ** 2
    return Vector((math.cos(a) * r + 0.03 * math.sin(u * 6), y, math.sin(a) * r)), u, 0.0, 0.5, 0.1 + 0.9 * abs(u - 0.5) * 2
yuzey(bag, 10, 6).kur("bag", kapali=True)


def cokus(u, v):
    a = v * math.tau
    h = 1.8 * u
    r = (0.42 + 0.12 * math.sin(u * 7) * (1 - u) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 4)))) * (1 - 0.45 * u ** 2)
    if u < 0.12:
        r += (0.12 - u) / 0.12 * 0.35
    g = 0.8 if (u < 0.08 or math.sin(a * 4 + u * 9) > 0.9) else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, g, 0.5, 1.0 - 0.85 * u
yuzey(cokus, 12, 16).kur("cokus", kapali=True)


def vurus(u, v):
    a = (v - 0.5) * math.pi * 1.2
    r = 0.35 + 0.5 * u
    w = max(0.0, math.cos(a)) ** 0.7
    p = Vector((math.sin(a) * r, math.cos(a) * r * 0.6, (u - 0.5) * 0.25 * w))
    return p, u, (0.85 if u > 0.65 else 0.0), 0.5, 1.0 - 0.7 * u
yuzey(vurus, 5, 16, kutup=False, acik_v=True).kur("vurus")


def leke(u, v):
    a = v * math.tau
    R = 1.0 + 0.14 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.3)))
    r = R * max(u, 0.02)
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.02)), u, (0.65 if u > 0.93 else 0.0), 0.5, 1.0 - 0.8 * u
yuzey(leke, 4, 24, kutup=False).kur("leke")

disa_aktar("suiton_mizukagami_no_jutsu")
if "--onizle" in sys.argv:
    onizle_su("suiton_mizukagami_no_jutsu", "W", yerlesim={"bag": (2.0, 0, 0), "cokus": (3.2, 0, -1), "vurus": (-2.6, 0, 0), "leke": (0, 0, -1.3)},
              acilar=[("on", (0.5, 8, 0.5), (0, 0, 0), 6.0), ("capraz", (-5, 5, 3), (0, 0, 0), 7.0)])
