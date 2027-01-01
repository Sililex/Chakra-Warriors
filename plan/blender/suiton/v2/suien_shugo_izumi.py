# Suien: Shugo Izumi v2 (Suiton rehberi kart 109): yürüyen kullanıcıyı örten ince yeşil su kubbesi. Palet G.
# Yarıçap 1 (oyunda 4.6). Kubbe tek kabuk değil: aralarında boşluk olan akan meridyen şeritleri (içerisi görünür, yarı saydam kabuk yok).
# Parçalar: serit (dipten tepeye tek meridyen şeridi; oyunda 14 kopya döner; UV.x tepeden dibe -> akış aşağı), taban (dipte akan halka),
# yay (hazırlıkta ayaktan kalkıp baş üstünde birleşen ince yay), cukur (emilen küçük mermide açılan dalga çukuru).
# Çıkış: godot/data/fx_suien_shugo_izumi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(109)
N = 14
EN = math.tau / N * 0.42          # şerit açısal eni (boşluk %58)


def serit(u, v):
    # u: tepe (0) -> dip (1); v: şerit eni
    el = (1.0 - u) * math.pi / 2                     # yükseklik açısı
    gen = EN * (0.25 + 0.75 * math.sin(min(1.0, u * 1.6 + 0.05) * math.pi / 2))   # tepede incelir
    a = (v - 0.5) * gen + 0.06 * math.sin(u * 7.0)   # hafif kıvrım
    r = 1.0 + 0.015 * math.sin(u * 19 + v * 3)
    x = math.cos(el) * math.cos(a) * r
    y = math.cos(el) * math.sin(a) * r
    z = math.sin(el) * r * 0.92
    kp = 0.6 + (abs(v - 0.5) * 2 - 0.75) * 1.4         # yalnız şerit kenarı köpük (sürekli)
    return (Vector((x, y, z)), u, kp, u, 1.0 - 0.6 * (1 - u))
yuzey(serit, 22, 4).kur("serit")


def taban(u, v):
    a = v * math.tau
    r = 0.98 + 0.08 * u
    z = 0.06 * math.sin(u * math.pi)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.45 + 0.3 * math.sin(a * N), v, 1.0)
yuzey(taban, 3, 70, kapali_v=True).kur("taban")

# yay: ayaktan kalkıp tepede birleşen yarım yay (dip a=0 -> tepe), A dipte yüksek: oyunda dipten tepeye açılır
pts = [Vector((math.cos((i / 16) * math.pi / 2) * 1.0, 0, math.sin((i / 16) * math.pi / 2) * 0.92)) for i in range(17)]
yy = cubuk(pts, lambda u: (0.035 * (1 - 0.5 * u) + 0.01, 0.02), m=6, foam=lambda u, a: 0.55 + 0.3 * math.cos(a), alfa=lambda u: 1.0 - u)
yy.kur("yay")


def cukur(u, v):
    a = v * math.tau
    r = 0.15 + 0.85 * u
    z = -0.12 * (1 - u) ** 2 + 0.06 * math.sin(u * math.pi)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.6 + (u - 0.7) * 2.0, v, 1.0 - 0.8 * u)
yuzey(cukur, 4, 24, kapali_v=True).kur("cukur")

disa_aktar("suien_shugo_izumi", seviye=1)

if "--onizle" in sys.argv:
    import copy
    src = bpy.data.objects["serit"]
    for k in range(1, N):
        o = src.copy(); o.data = src.data; o.rotation_euler = (0, 0, k * math.tau / N)
        bpy.context.scene.collection.objects.link(o)
    bpy.data.objects["yay"].location = (2.6, 0, 0)
    bpy.data.objects["cukur"].location = (2.6, 1.5, 0.5)
    bpy.data.objects["cukur"].scale = (0.4, 0.4, 0.4)
    goster("suien_shugo_izumi", "sG", acilar=[("capraz", (5, -5, 3), (1, 0, 0.4), 5.0), ("yan", (0.6, -7, 0.6), (0.6, 0, 0.5), 4.5)])
