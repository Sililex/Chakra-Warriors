# 086 Mekura Awa: yüz hizasında parlayıp hedef takibini bozan küçük mercek zarlar (Suiton rehberi, palet B; mürekkep YOK).
# Parçalar: mercek (yassı mercek biçimli küçük zar), yildiz (açılıp hemen sönen dört kollu keskin ışık yıldızı, +Y'ye bakar),
# kivilcim (altı kollu küçük yıldız; hedefin göz hizasında kısa süre dönen pırıltı).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "mekura_awa"
basla(86)

m = kure(0.13, 0.13, 0.075, m=16, n=9, evre=0.3)
donustur(m, don=(90, 0, 0))   # mercek yüzü ileri (+Y) bakar
m.A = [1.0] * len(m.V)
kur(m, "mercek")


def isik_yildiz(kol, uzun, en, kalin, uzunlar=None):
    def kenar(a):
        k = int(round(a / math.tau * kol)) % kol
        L = uzunlar[k] if uzunlar else 1.0
        return en + (1.0 - en) * L * (0.5 + 0.5 * math.cos(a * kol)) ** 14
    y = disk(uzun, halka=2, dilim=kol * 14, kenar=kenar, yuk=lambda x, yy, rr: kalin * (1 - rr) ** 2)
    alt = disk(uzun, halka=1, dilim=kol * 14, kenar=kenar, yuk=lambda x, yy, rr: -kalin * (1 - rr) ** 2)
    alt.F = [tuple(reversed(f)) for f in alt.F]
    y.ekle(alt)
    r_ver(y, lambda v, r: min(1.0, math.hypot(v.x, v.y) / uzun))
    donustur(y, don=(90, 0, 0))
    y.A = [1.0 - 0.8 * r for r in y.R]
    return y


kur(isik_yildiz(4, 0.45, 0.12, 0.03, [1.0, 0.7, 1.0, 0.7]), "yildiz")
kur(isik_yildiz(6, 0.12, 0.2, 0.012, [1.0, 0.6, 0.85, 0.6, 1.0, 0.6]), "kivilcim")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"mercek": (0, 0, 1.5), "yildiz": (1.0, 0, 1.5), "kivilcim": (1.9, 0, 1.5)}
    tur = {"mercek": ("zar", "B"), "yildiz": ("oz", "FFFFFF"), "kivilcim": ("oz", "DFF9FF")}
    onizle(ID, tur, [("on", (1.0, -3.5, 1.5), (1.0, 0, 1.5), 45), ("capraz", (2.6, -2.5, 2.3), (1.0, 0, 1.5), 45)], yer)
