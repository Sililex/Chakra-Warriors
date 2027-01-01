# Enton: Yasaka no Magatama v2 (Katon rehberi kart 11): delikli, virgül kuyruklu kara magatama dizisi (palet B).
# YALNIZ MODEL (oyuna bağlanmadı: teknik Susanoo gövdesini kullanıyor; rehber talimatı gereği Susanoo bedenli teknikler ayrı işte).
# Parçalar: magatama (yuvarlak baş + ortada gerçek delik + kıvrık virgül kuyruğu; parlama deliği doldurmaz),
#           halka (hazırlıkta elin düzleminde sırayla beliren ince halka), iz (yalnız kıvrık uçtan çıkan kara alev dili),
#           kirik_a / kirik_b (çarpışmada ikiye ayrılan dış yay), cokme (merkeze çöken kara alev).
# Ölçü: baş yarıçapı 0.5 m; Godot'ta Susanoo boyuna göre ölçeklenir. Eksen: magatama XZ düzleminde (yüzü +Y'ye bakar).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(11)
RB, RD = 0.5, 0.17   # baş yarıçapı, delik yarıçapı


def magatama_yap(ton_dis=0.3, kal=0.16):
    """kesiti yuvarlak kalın şerit: baş halkası (delik çevresi) + başın dış kenarından devam edip sivrilen virgül kuyruğu"""
    y = Yap()
    # baş: deliğin çevresinde kalın simit (iç yarıçap RD, dış RB) — XZ düzleminde
    orta = (RB + RD) * 0.5
    kal0 = (RB - RD) * 0.5
    pts = [Vector((math.cos(i / 24 * math.tau) * orta, 0, math.sin(i / 24 * math.tau) * orta)) for i in range(25)]
    y.ekle(tup(pts, lambda u: (kal, kal0), m=8, bas=1.0, ton=ton_dis, evre=0.1, kapa_bas=False))
    # kuyruk: başın alt-dış kenarından (açı -90°) çıkıp geriye kıvrılır, sivrilir
    kp = []
    for i in range(14):
        u = i / 13
        a = -math.pi * 0.5 - u * math.pi * 0.8
        rr = orta + 0.08 + 0.75 * u ** 0.9            # baştan dışa açılan sarmal: virgül kuyruğu başın yanından ayrı görünür
        kp.append(Vector((math.cos(a) * rr + 0.12 * u, 0, math.sin(a) * rr - 0.1 * u)))
    y.ekle(tup(kp, lambda u: (kal * (1 - u) ** 0.8 + 0.01, kal0 * (1 - u) ** 0.9 + 0.01), m=8, bas=1.0, ton=ton_dis - 0.05, evre=0.4))
    return y, kp


m, kp = magatama_yap()
# kenar ışığı: başın dış kenarında ince açık mor çizgi (deliğe değil, dışa)
ke = [Vector((math.cos(i / 30 * math.tau) * (RB + 0.005), 0.0, math.sin(i / 30 * math.tau) * (RB + 0.005))) for i in range(12, 31)]
m.ekle(tup(ke, lambda u: (0.02, 0.025), m=4, bas=1.0, ton=1.0, kapa_bas=False))
m.kur("magatama")

# ---------------------------------------------------------------- iz: yalnız kıvrık uçtan çıkan kara alev dili (uçtan geriye)
uc = kp[-1]
yol = [uc + Vector((-0.05 * i, 0, -0.12 * i + 0.03 * math.sin(i))) for i in range(9)]
tup(yol, lambda u: (0.08 * (1 - u) ** 0.7 + 0.005, 0.05 * (1 - u) + 0.005), m=5, bas=1.0, ton=0.15, dondur=2.0).kur("iz")

# ---------------------------------------------------------------- hazırlık halkası: ince, yarıçap 0.8
pts = [Vector((math.cos(i / 40 * math.tau) * 0.8, 0, math.sin(i / 40 * math.tau) * 0.8)) for i in range(41)]
tup(pts, lambda u: (0.025, 0.025), m=4, bas=1.0, ton=0.6, kapa_bas=False).kur("halka")

# ---------------------------------------------------------------- çarpışma: dış yay ikiye ayrılır
for ad, a0, a1 in (("kirik_a", 0.15, math.pi * 0.95), ("kirik_b", math.pi * 1.05, math.tau - 0.15)):
    orta = (RB + RD) * 0.5
    pts = [Vector((math.cos(a0 + (a1 - a0) * i / 12) * orta, 0, math.sin(a0 + (a1 - a0) * i / 12) * orta)) for i in range(13)]
    tup(pts, lambda u: (0.15 * math.sin(u * math.pi) ** 0.4 + 0.01, 0.16 * math.sin(u * math.pi) ** 0.4 + 0.01), m=7, bas=1.0, ton=0.3).kur(ad)

# ---------------------------------------------------------------- çökme: merkeze çöken kara alev (içe kıvrılan diller)
c = Yap()
for i in range(7):
    a = i / 7 * math.tau
    p0 = Vector((math.cos(a) * 0.9, 0, math.sin(a) * 0.9))
    yol = [p0.lerp(Vector((0, 0.3, 0)), j / 7) + Vector((0, 0.35 * math.sin(j / 7 * math.pi), 0)) for j in range(8)]
    c.ekle(tup(yol, lambda u: (0.14 * (1 - u) + 0.01, 0.09 * (1 - u) + 0.01), m=5, bas=1.0, ton=0.2 + 0.1 * (i % 2)))
c.kur("cokme")

disa_aktar("enton_yasaka_no_magatama")
if "--onizle" in sys.argv:
    def _kam(*a_):
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    bpy.app.handlers.render_pre.append(lambda *a_: setattr(bpy.context.scene.world, "color", (0.62, 0.6, 0.58)))
    onizle("enton_yasaka_no_magatama", "B", yerlesim={"halka": (2.2, 0, 0), "kirik_a": (-2.2, 0, 0.3), "kirik_b": (-2.2, 0, -0.3), "cokme": (0, 0, -2.2)},
           acilar=[("on", (0, -8, 0), (0, 0, -0.5), 6.5), ("capraz", (3, -5, 3), (0, 0, -0.4), 6.5)])
