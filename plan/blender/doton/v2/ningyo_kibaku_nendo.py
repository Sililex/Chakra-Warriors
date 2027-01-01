# Ningyō Kibaku Nendo v2 (Doton rehberi kart 087, palet K): küçük eklemli kil bebekler (iri öne düşük fasulye baş, kısa gövde,
# topuz kollar, şişkin baldırlı ince bacaklar). Parçalar (dönme noktaları orijinde; Blender +Y ileri, +Z yukarı):
# govde (kalça orijinde, yukarı 0.25), bas (boyun orijinde), goz (iki kara nokta, başla aynı uzayda), kol_ust / kol_alt (omuz / dirsek
# orijinde, aşağı), bacak_ust / bacak_alt (kalça / diz orijinde, aşağı), pat (yuvarlak kabaran top), halka (ayak hizasında alçak halka),
# duman. Bebek boyu ~0.85 m (ayak tabanı kalçanın 0.4 m altı).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(87)
ID = "ningyo_kibaku_nendo"
kr = kil_renk(alt_koyu=0.4, tohum=13.0)
mb("govde", [elips((0, 0, 0.12), 0.11, (0.95, 0.8, 1.25)), top((0, 0.0, 0.0), 0.1)], res=0.02, colfn=kr, azalt_oran=0.1)
mb("bas", [elips((0, 0.08, 0.13), 0.17, (1.0, 1.25, 0.85)), elips((0, 0.16, 0.07), 0.11, (0.9, 1.0, 0.7))], res=0.025, colfn=kr, azalt_oran=0.1)
mb("goz", [top((0.07, 0.29, 0.14), 0.026), top((-0.07, 0.29, 0.14), 0.026)], res=0.012, colfn=lambda co, no: (1.0, 0.2, 0.5, 1.0), azalt_oran=0.06)
mb("kol_ust", [caps((0, 0, 0), (0, 0, -0.12), 0.035)], res=0.02, colfn=kr, azalt_oran=0.12)
mb("kol_alt", [caps((0, 0, 0), (0, 0.0, -0.08), 0.032), top((0, 0.0, -0.12), 0.05)], res=0.02, colfn=kr, azalt_oran=0.12)
mb("bacak_ust", [caps((0, 0, 0), (0, 0, -0.18), 0.035)], res=0.02, colfn=kr, azalt_oran=0.12)
mb("bacak_alt", [elips((0, -0.01, -0.07), 0.05, (0.9, 1.0, 1.5)), caps((0, 0, -0.1), (0, 0, -0.2), 0.025), elips((0, 0.03, -0.215), 0.03, (1.0, 1.8, 0.6))],
   res=0.02, colfn=kr, azalt_oran=0.12)
patlama("pat", 1.0, loblar=10, tohum=21, yukari=0.3, azalt_oran=0.16)
# ayak hizasında alçak halka: yatık, loblu tek parça
random.seed(5)
el = []
for i in range(16):
    a = i / 16 * math.tau
    el.append(elips((math.cos(a) * 1.0, math.sin(a) * 1.0, 0), 0.16 + 0.04 * random.random(), (1.0, 1.0, 0.5), k=3.0))


def halka_renk(co, no):
    r = math.hypot(co.x, co.y)
    return (max(0.0, min(1.0, abs(r - 1.0) * 4.0)), 0.2, 0.5, max(0.02, min(1.0, 0.5 + 0.5 * noise.noise(co * 3.0))))


mb("halka", el, res=0.07, colfn=halka_renk, azalt_oran=0.06)
mb("duman", [top((0, 0, 0), 0.5), top((0.38, 0.1, 0.2), 0.36), top((-0.36, -0.12, 0.22), 0.36), top((0.05, 0.15, 0.5), 0.32)],
   res=0.09, colfn=lambda co, no: (0.8 + 0.2 * no.z, 0.2, 0.5, max(0.05, min(1.0, 0.4 + co.z * 0.6 + 0.3 * noise.noise(co * 3)))), azalt_oran=0.08)

disa_aktar(ID, {"kurum": kurum_dokusu(96, 17, koyu=0.06, ic=0.5, isin=0)})
if "--onizle" in sys.argv:
    # önizleme için parçalar bebek duruşunda
    yer = {"govde": (0, 0, 0.4), "bas": (0, 0, 0.66), "goz": (0, 0, 0.66), "kol_ust": (0.13, 0, 0.6), "kol_alt": (0.13, 0, 0.48),
           "bacak_ust": (0.06, 0, 0.4), "bacak_alt": (0.06, 0, 0.22), "pat": (-2.5, 1.5, 0.6), "halka": (2.5, 1.5, 0.1), "duman": (0, -2.5, 0.8)}
    onizle_isik(ID, renkler={"pat": "PAT", "halka": "PAT", "duman": "DUMAN", "goz": "KOYU"}, varsayilan="K", yerlesim=yer,
                acilar=[("on", (0.3, 5, 0.6), (0.0, 0, 0.45), 1.6), ("yan", (5, 0.1, 0.6), (0.0, 0, 0.45), 1.6), ("genel", (-3, 6, 3), (0, 1.5, 0.3), 8.0)])
