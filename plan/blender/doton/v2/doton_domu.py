# Doton: Domu v2 (Doton rehberi kart 055): koyu, yoğun, bedene yapışık sertleşme. Asıl görünüş kişinin KENDİ teninde
# (oyunda kaplama gölgelendiricisi: göğüsten kollara yürüyen koyu sınır, geniş mat yüzler); burada yalnız onun katı parçaları:
# engellenen kesikte kalan kuru sıyırma çizgisi (ince, açık tonlu taş kıymığı; 2 çeşit), bedenden dökülen koyu taneler (3).
# Çıkış: godot/data/fx_doton_domu.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(55)
ID = "doton_domu"


def renk_siyirma(co, pah, n, fi):
    return (1.0, 0.85, 0.5, 0.15 + 0.8 * min(1.0, abs(co.x) / 0.13))   # tamamı ışık alan sırt; uçlardan çözülür


for i, (b, t) in enumerate([((0.26, 0.026, 0.014), 551), ((0.2, 0.022, 0.012), 552)]):
    bm = kaya_bm(b, kesik=3, pah=0.004, tohum=t, alt_duz=False, kes_min=0.42, kes_max=0.48)
    # uçları sivrilt (kıymık)
    for v in bm.verts:
        k = 1.0 - (abs(v.co.x) / (b[0] * 0.5)) ** 2 * 0.75
        v.co.y *= k
        v.co.z *= k
        v.co.z += 0.012 * (1 - (2 * v.co.x / b[0]) ** 2)     # hafif kavis
    kaya_nesne("siyirma%d" % i, bm, renk=renk_siyirma)

for i, (b, t) in enumerate([((0.05, 0.04, 0.02), 553), ((0.04, 0.035, 0.018), 554), ((0.06, 0.04, 0.022), 555)]):
    kaya_nesne("tane%d" % i, kaya_bm(b, kesik=3, pah=0.006, tohum=t, alt_duz=False))

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["siyirma1"].location = (0, 0.1, 0.06)
    for i in range(3):
        bpy.data.objects["tane%d" % i].location = (-0.1 + i * 0.1, -0.12, 0.0)
    onizle_d(ID, "A", acilar=[("on", (0, -1, 0.3), (0, 0, 0), 0.45), ("yan", (1, 0, 0.3), (0, 0, 0), 0.45),
                              ("omuz", (0.4, -0.5, 0.4), (0, 0, 0), -60), ("ust", (0, 0, 1.2), (0, 0, 0), 0.45)], zemin=False)
