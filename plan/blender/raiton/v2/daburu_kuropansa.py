# Raiton: Daburu Kuropansā v2 (Raiton rehberi kart 090, palet B): yandan kıskaç kuran iki kara panter.
# Parçalar: panter gövdesi (kapalı mat koyu form: kısa burun, yüksek kürek kemikleri, uzun boyun-göğüs; ayaksız; +Y burun, ayak tabanı z=0),
# ön bacak / arka bacak (omuz / kalça kökte, aşağı uzanır; Godot'ta koşu salınımı), kuyruk (kökte, geriye), gövde kenar damarı (tek taraflı açık
# kenar: sırt, kürek, bacak arkası), iki panter arası ince bağ (bag, +Y birim), kara çatallanma (patla), doğuş çakması (cakma), iz dokusu.
# Çıkış: godot/data/fx_daburu_kuropansa.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(90)
rnd = random.Random(90)


def renk(p, n):
    return (1.0 if p.z > 0.55 else 0.15, 0.85 if n.z > 0.6 else 0.3, 0.5, 1.0)


gov = metatop("govde", [
    ((0, 0.45, 0.95), (0.3, 0.45, 0.3), None),              # göğüs
    ((0, -0.35, 0.92), (0.25, 0.52, 0.25), None),           # bel / kalça
    ((0.15, 0.5, 1.17), (0.11, 0.2, 0.1), (0, 0, -10)),     # yüksek kürek kemikleri
    ((-0.15, 0.5, 1.17), (0.11, 0.2, 0.1), (0, 0, 10)),
    ((0, 0.86, 1.08), (0.17, 0.26, 0.18), (-35, 0, 0)),     # boyun
    ((0, 1.13, 1.18), (0.2, 0.22, 0.18), None),             # baş
    ((0, 1.33, 1.1), (0.12, 0.11, 0.09), None),             # kısa burun
    ((0.11, 1.08, 1.36), (0.055, 0.03, 0.07), (0, 0, -15)), # kulak
    ((-0.11, 1.08, 1.36), (0.055, 0.03, 0.07), (0, 0, 15)),
    ((0, -0.55, 0.9), (0.24, 0.25, 0.24), None),            # kalça yuvarlağı
], cozunurluk=0.07, renk_fn=renk)

ON = metatop("on_bacak", [
    ((0, 0, -0.2), (0.11, 0.13, 0.28), None),
    ((0, 0.03, -0.58), (0.075, 0.08, 0.26), None),
    ((0, 0.09, -0.86), (0.095, 0.13, 0.055), None),
], cozunurluk=0.05, renk_fn=lambda p, n: (1.0 if p.z > -0.4 else 0.15, 0.6 if n.y < -0.5 else 0.3, 0.5, 1.0))
ARKA = metatop("arka_bacak", [
    ((0, 0.04, -0.18), (0.13, 0.18, 0.27), None),
    ((0, -0.12, -0.52), (0.07, 0.08, 0.24), (28, 0, 0)),
    ((0, -0.02, -0.82), (0.09, 0.13, 0.055), None),
], cozunurluk=0.05, renk_fn=lambda p, n: (1.0 if p.z > -0.4 else 0.15, 0.6 if n.y < -0.5 else 0.3, 0.5, 1.0))
KUY = metatop("kuyruk", [((0, -0.12 - i * 0.14, 0.02 * i - 0.004 * i * i), (0.06 - i * 0.004, 0.1, 0.06 - i * 0.004), None) for i in range(8)],
              cozunurluk=0.045, renk_fn=lambda p, n: (1.0, 0.6 if n.z > 0.5 else 0.3, 0.5, 1.0))

# kenar damarı: sırt çizgisi + kürek + kalça kenarı (tek taraflı açık kenar elektriği)
y = Y2()
sirt = yuzey_yolu(gov, [Vector((0, 1.0 - i * 0.2, 1.6)) for i in range(10)], 0.015)
y.ekle(kanal(y, sirt, 0.05, 0.03, 1.0, 0.1))
for s in (-1, 1):
    kr = yuzey_yolu(gov, [Vector((0.4 * s, 0.75 - i * 0.12, 1.1 - i * 0.04)) for i in range(5)], 0.015)
    y.ekle(kanal(y, kr, 0.035, 0.02, 0.5, 0.4))
    kl = yuzey_yolu(gov, [Vector((0.4 * s, -0.25 - i * 0.12, 1.05 - i * 0.05)) for i in range(5)], 0.015)
    y.ekle(kanal(y, kl, 0.035, 0.02, 0.5, 0.6))
y.kur("damar", sert=True)
y = Y2()   # bacak arkası damarı (her iki bacak türü için ortak değil: ön)
y.ekle(kanal(y, yuzey_yolu(ON, [Vector((0, -0.3, -0.1 - i * 0.15)) for i in range(6)], 0.012), 0.03, 0.02, 0.6, 0.3))
y.kur("on_damar", sert=True)
y = Y2()
y.ekle(kanal(y, yuzey_yolu(ARKA, [Vector((0, -0.35, -0.05 - i * 0.15)) for i in range(6)], 0.012), 0.03, 0.02, 0.6, 0.5))
y.kur("arka_damar", sert=True)

# bağ (birim, ince, alçak)
y = Y2()
simsek(y, (0, 0, 0), (0, 1.0, 0), 0.035, rnd, n=12, sapma=0.04, G=0.4, dal=1, dal_boy=0.08)
y.kur("bag", sert=True)

# kara çatallanma: merkezden 9 kalın kırık kol (yukarı-dışa) + yere yatık 6 kol
y = Y2()
for k in range(9):
    d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.1, 1))).normalized()
    simsek(y, (0, 0, 0.3), d * rnd.uniform(1.8, 2.8) + Vector((0, 0, 0.3)), 0.2 if k % 3 == 0 else 0.13, rnd, n=6, sapma=0.15, G=1.0 if k % 3 == 0 else 0.6, dal=2, dal_boy=0.35)
for k in range(6):
    a = k / 6 * math.tau
    pts = kirik((0, 0, 0.05), (math.cos(a) * 2.4, math.sin(a) * 2.4, 0.05), 5, 0.12, rnd)
    pts = [Vector((p.x, p.y, 0.05)) for p in pts]
    y.ekle(kanal(y, pts, 0.14, 0.04, 0.8, k / 6, yassi=Vector((0, 0, 1))))
y.kur("patla", sert=True)

# doğuş çakması: küçük basık yıldız
y = Y2()
for k in range(8):
    a = k / 8 * math.tau
    simsek(y, (0, 0, 0), (math.cos(a) * 0.7, math.sin(a) * 0.7, rnd.uniform(-0.1, 0.5)), 0.08, rnd, n=3, sapma=0.2, G=0.7, dal=0)
y.kur("cakma", sert=True)

disa_aktar("daburu_kuropansa", {"iz": catlak_dokusu(160, 90, kol=8, leke=0.4, renk=(0.03, 0.03, 0.06))})
if "--onizle" in sys.argv:
    B3 = ["3A3F6A", "202344", "090B16"]
    yer = {"govde": (0, 0, 0), "damar": (0, 0, 0), "on_bacak": (0.18, 0.5, 0.88), "on_damar": (0.18, 0.5, 0.88), "arka_bacak": (0.18, -0.55, 0.88),
           "arka_damar": (0.18, -0.55, 0.88), "kuyruk": (0, -0.75, 0.95), "patla": (4, 0, 0), "cakma": (7, 0, 0.5), "bag": (-2, 0, 1)}
    import bpy as _b
    for ad in ("on_bacak", "arka_bacak"):
        cp = _b.data.objects[ad].copy(); cp.data = _b.data.objects[ad].data
        cp.location = (-0.18, yer[ad][1], yer[ad][2]); _b.context.scene.collection.objects.link(cp)
        cp.name = ad + "_sol_onizleme"
    onizle2("daburu_kuropansa", "B", yerlesim=yer,
            govde={"govde": B3, "on_bacak": B3, "arka_bacak": B3, "kuyruk": B3, "on_bacak_sol_onizleme": B3, "arka_bacak_sol_onizleme": B3},
            acilar=[("yan", (2, -9, 1.0), (2, 0, 0.9), 9.5), ("capraz", (-3.5, 3.5, 2.2), (0, 0.2, 0.8), 3.4)])
