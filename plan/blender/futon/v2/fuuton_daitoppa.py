# Fūton: Daitoppa v2 (Fūton rehberi kart 002, palet H): yere yakın geniş fırtına cephesi.
# Merkezde açık koridor; iki yanda dışa kıvrılan kalın hava sırtları (C kesitli, üç kat); önde alçak, öne bombeli basınç cephesi ve
# arkasında kesik ince yaylar; koridor kenarında yere yakın hız çizgileri; ağızdan çıkan nefes lifleri. Toz oyunda cepheyi geriden izler.
# Ölçü: kök = atanın ayağı (zemin), +Y ileri; cephe 14 m'ye kadar gider (isabet küreleri 2..11.6 m, yarıçap 1.5..3.5).
# Çıkış: godot/data/fx_fuuton_daitoppa.bin ; önizleme: --onizle (ön / yan / omuz / üst, gündüz taş + gece orman, normal ve %25 hız şeridi)
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f01_10_yardim import *

basla(202)
L = 14.0

# ---------------------------------------------------------------- 1) yan sırtlar: ağızdan çıkıp genişleyerek yere inen, dışa kıvrılan kalın hava sırtları
for yan, ad in ((1, "sirt_R"), (-1, "sirt_L")):
    y = Y2()
    for k, (h_son, gen_son, gec) in enumerate(((0.35, 1.15, 0.0), (1.25, 0.95, 0.06), (2.3, 0.75, 0.12))):
        pts = []
        for i in range(11):
            u = i / 10
            x = yan * (0.25 + (3.6 + k * 0.55) * u ** 1.25)
            yy = 1.4 + (L - 1.4 - k * 1.2) * u
            z = 1.55 + (h_son - 1.55) * min(1.0, u * 1.6) + 0.18 * math.sin(u * 7 + k * 2) * u
            pts.append(Vector((x, yy, z)))
        pts = yumusat(pts, 13)
        # normal: dışa + hafif yukarı -> şerit dikine durur, C kesit dışa açılır (kıvrılan sırt)
        y.ekle(serit(pts, lambda u, g=gen_son: 0.25 + (g - 0.25) * u ** 0.8, yukari=lambda u, yan=yan: Vector((yan, 0, 0.8 + 0.4 * u)),
                     kama=0.18, kivrim=0.28, G=lambda v, u: max(0.0, 1.0 - v * 1.5), B=0.15 + 0.3 * k + (0.5 if yan < 0 else 0.0), uv_boy=2.2))
    y.kur(ad)

# ---------------------------------------------------------------- 2) cephe: alçak, öne bombeli geniş basınç yayı (yerel kök = cephe merkezi, yerde)
y = Y2()
pts = []
for i in range(15):
    u = i / 14
    x = -4.6 + 9.2 * u
    q = 1.0 - (x / 4.6) ** 2
    pts.append(Vector((x, 1.4 * q, 0.55 + 0.35 * q)))
y.ekle(serit(pts, lambda u: 0.32 + 0.45 * math.sin(u * math.pi), yukari=Vector((0, 1, 0.25)), kama=0.3, kivrim=0.12, R=iki_uc, uv_boy=2.0,
             G=lambda v, u: max(0.0, 1.0 - v * 1.3), B=0.2))
y.kur("cephe")

# ---------------------------------------------------------------- 3) cephenin arkasındaki kesik ince yaylar (üç parça, iki sıra)
y = Y2()
for sira in range(2):
    for k in range(3):
        a0 = -1.0 + k * 0.7 + random.uniform(-0.05, 0.05)
        pts = []
        for i in range(8):
            u = i / 7
            x = 4.4 * (a0 + 0.55 * u)
            q = 1.0 - (x / 4.6) ** 2
            pts.append(Vector((x, 1.2 * q - 0.9 - sira * 0.9, 0.4 + 0.5 * q + sira * 0.25)))
        y.ekle(serit(pts, 0.16 - sira * 0.04, yukari=Vector((0, 1, 0.2)), kama=0.3, R=iki_uc, G=lambda v, u: 0.5 * max(0.0, 1 - v * 1.5), B=random.random()))
y.kur("cephe_iz")

# ---------------------------------------------------------------- 4) hız çizgileri: koridorun iki kenarında, yere yakın, ince ve kesik (orta açık kalır)
y = Y2()
for k in range(8):
    yan = 1 if k % 2 == 0 else -1
    x0 = yan * random.uniform(0.9, 1.6)
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(Vector((x0 + yan * 2.0 * u ** 1.4, 1.5 + random.uniform(0, 2) + (L - 4.0) * u, random.uniform(0.15, 0.7) + 0.1 * math.sin(u * 5))))
    y.ekle(serit(yumusat(pts, 10), lambda u: 0.07 * (1 - 0.4 * u), yukari=Vector((0, 0, 1)), kama=0.3, G=lambda v, u: 0.3, B=random.random(), uv_boy=2.5))
y.kur("hiz")

# ---------------------------------------------------------------- 5) nefes: ağızdan (0, 0.35, 1.55) açılan kısa kıvrık lifler (hazırlık -> cephe geçişi)
y = Y2()
for k in range(7):
    a = k / 7 * math.tau
    pts = []
    for i in range(8):
        u = i / 7
        r = 0.06 + 0.9 * u ** 1.2
        aa = a + u * 0.9
        pts.append(Vector((math.cos(aa) * r, 0.35 + 2.4 * u, 1.55 + math.sin(aa) * r * 0.7 - 0.5 * u * u)))
    y.ekle(serit(pts, lambda u: 0.05 + 0.12 * u, yukari=lambda u, a=a: Vector((math.cos(a + u * 0.9), 0, math.sin(a + u * 0.9))), kama=0.25, B=k / 7))
y.kur("nefes")

disa_aktar("fuuton_daitoppa")

# =================================================================== önizleme (oyundaki zaman çizelgesinin eşi)
if "--onizle" in sys.argv:
    malzeme_ver({n: ("akim", "fH") for n in ("sirt_R", "sirt_L", "cephe", "cephe_iz", "hiz", "nefes")})
    CEPHE_T = 0.32

    def durum(t):
        u = min(1.0, t / CEPHE_T)
        e = 1.0 - (1.0 - u) ** 2
        cy = 1.2 + (L - 1.2) * e
        ob = bpy.data.objects["cephe"]; ob.location = (0, cy, 0); ob.scale = (0.3 + 0.7 * e, 1.0, 0.75 + 0.25 * e)
        ob = bpy.data.objects["cephe_iz"]; ob.location = (0, cy, 0); ob.scale = (0.3 + 0.7 * e, 1.0, 0.75 + 0.25 * e)
        son_c = min(1.0, max(0.0, (t - 0.42) / 0.2))
        prm("cephe", yuru=min(2.0, t / 0.04 * 2), sonum=son_c, zaman=t, bosluk=0.22, akis=3.0)
        prm("cephe_iz", yuru=min(2.0, max(0.0, (t - 0.05) / 0.06) * 2), sonum=min(1.0, max(0.0, (t - 0.3) / 0.25)), zaman=t, bosluk=0.3, akis=5.0)
        for n in ("sirt_R", "sirt_L"):
            prm(n, yuru=e * 1.02, sonum=min(1.0, max(0.0, (t - 0.45) / 0.45)), zaman=t, bosluk=0.38, akis=6.0)
        prm("hiz", yuru=min(2.0, max(0.0, (t - 0.04) / CEPHE_T) * 1.05), sonum=min(1.0, max(0.0, (t - 0.35) / 0.3)), zaman=t, bosluk=0.5, akis=9.0)
        prm("nefes", yuru=min(2.0, t / 0.08 * 2), sonum=min(1.0, max(0.0, (t - 0.1) / 0.18)), zaman=t, bosluk=0.2, akis=6.0)

    A = standart_acilar(L, 1.0, 10.0)
    for isik in ("gunduz", "gece"):
        cek_hepsi("fuuton_daitoppa", durum, 0.27, A, isik)
    zn = [k * 6 / 60 for k in range(8)]                 # normal hız: 60 kare/sn'de her 6. kare (0.1 sn)
    zy = [0.1 + k * 3 / 240 for k in range(8)]          # %25 hız: 60 kare/sn gösterimde her 3. kare (gerçek 0.0125 sn)
    serit_kareler("fuuton_daitoppa", durum, zn, A[3], "gunduz", "serit_normal")
    serit_kareler("fuuton_daitoppa", durum, zy, A[2], "gece", "serit_yavas25")
