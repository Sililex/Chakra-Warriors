# Jōki Bōi (Suiton rehberi kart 026, palet K): iç basınçla genişleyen buhar klonu (su + buhar dev adam, ~3.2 m).
# Parçalar (Blender +Y = yüzü, +Z yukarı). Oyunda parçalar kendi eklem noktalarından döner (yürüyüş her karede):
#   govde : kalçadan başa iri gövde — dolgun göğüs, sarkık karın, kambur omuz kütlesi, gömük küçük baş (A alttan üste: alttan kurulur)
#   kol   : omuz ekleminden (orijin) sarkan kalın kol, iri yumruk (sağ; sol = X aynası)
#   bacak : kalça ekleminden (orijin) inen kısa kalın bacak + yayvan ayak
#   buhar : opak, kesik kenarlı buhar topağı (birleşik loblar; sis değil)
#   kabuk : patlamada açılan kavisli kabuk parçası (kalın, kenarı köpüklü)
#   gol   : çözülünce kalan birikinti
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "joki_boi"
basla(26)


def prof(u, tablo):
    for k in range(len(tablo) - 1):
        if tablo[k][0] <= u <= tablo[k + 1][0]:
            t = (u - tablo[k][0]) / (tablo[k + 1][0] - tablo[k][0])
            t = t * t * (3 - 2 * t)
            return tablo[k][1] + (tablo[k + 1][1] - tablo[k][1]) * t
    return tablo[-1][1]


# gövde: kalça (z 1.25) → baş tepesi (z 3.2)
GV = [(0.0, 0.0), (0.04, 0.45), (0.15, 0.62), (0.32, 0.7), (0.5, 0.74), (0.66, 0.78), (0.74, 0.7), (0.8, 0.32), (0.84, 0.27),
      (0.9, 0.3), (0.96, 0.24), (1.0, 0.0)]


def govde_fn(u, v):
    a = v * math.tau
    z = 1.25 + 1.95 * u
    r = prof(u, GV)
    ca, sa = math.cos(a), math.sin(a)
    rx = r * (1.0 + 0.32 * math.exp(-((u - 0.66) / 0.12) ** 2))     # omuz kütlesi geniş
    ry = r * (0.78 + 0.12 * (sa > 0) * math.exp(-((u - 0.3) / 0.15) ** 2))   # karın öne sarkar
    yy = sa * ry + (-0.18 * math.exp(-((u - 0.88) / 0.08) ** 2)) + (0.12 * math.exp(-((u - 0.68) / 0.1) ** 2) * (sa < 0) * -1)
    p = Vector((ca * rx, yy + 0.12 * math.exp(-((u - 0.9) / 0.06) ** 2), z - 0.08 * math.exp(-((u - 0.9) / 0.06) ** 2)))
    p += Vector((noise.noise(p * 1.3), noise.noise(p * 1.3 + Vector((3, 1, 0))), 0)) * 0.05
    # köpük: omuz üstü ve göğüs kıvrımı (buharın biriktiği yerler), sakin karın temiz
    g = 0.7 if (0.62 < u < 0.74 and math.cos(a) ** 2 > 0.5 and sa > -0.3) else 0.0
    return p, u, g, 0.4, 0.15 + 0.85 * u


yuzey(govde_fn, 30, 28).kur("govde")


def kol_fn(u, v):
    # orijin = omuz, -Z boyunca 1.55 m; yumruk ucu
    a = v * math.tau
    r = prof(u, [(0.0, 0.0), (0.05, 0.3), (0.3, 0.27), (0.45, 0.22), (0.55, 0.25), (0.75, 0.24), (0.82, 0.2), (0.9, 0.3), (0.97, 0.26), (1.0, 0.0)])
    p = Vector((math.cos(a) * r * 1.05, math.sin(a) * r * 0.9 + 0.08 * u, -1.55 * u))
    g = 0.68 if (u < 0.12 and math.sin(a) > 0) else 0.0
    return p, 0.3 + 0.7 * u, g, 0.4, 0.4 + 0.6 * u


yuzey(kol_fn, 22, 18).kur("kol")


def bacak_fn(u, v):
    a = v * math.tau
    r = prof(u, [(0.0, 0.0), (0.04, 0.33), (0.35, 0.3), (0.55, 0.24), (0.8, 0.26), (0.9, 0.3), (1.0, 0.0)])
    z = -1.3 * u
    ay = 0.0
    if u > 0.85:   # ayak öne uzanır, yassı
        ay = 0.25 * (u - 0.85) / 0.15
    p = Vector((math.cos(a) * r * 1.1, math.sin(a) * r + (ay if math.sin(a) > -0.2 else 0) + 0.05, z))
    if u > 0.9:
        p.z = max(p.z, -1.3)
    return p, 0.3, 0.0, 0.4, 0.05 + 0.5 * (1 - u)


yuzey(bacak_fn, 18, 16).kur("bacak")

# buhar topağı: lobların birleşik dış yüzeyi (kürenin yarıçapı loblarla şişer)
LOB = [(Vector((0.3, 0.1, 0.1)), 0.42), (Vector((-0.28, 0.05, 0.05)), 0.4), (Vector((0.0, -0.2, 0.32)), 0.38),
       (Vector((0.05, 0.25, -0.1)), 0.35), (Vector((0.0, 0.0, 0.0)), 0.48)]


def buhar_fn(u, v):
    a = v * math.tau
    th = u * math.pi
    d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), -math.cos(th)))
    best = 0.0
    for c, r in LOB:   # ışın boyunca en uzak lob yüzeyi
        b = d.dot(c)
        q = b * b - (c.length ** 2 - r * r)
        if q > 0:
            best = max(best, b + math.sqrt(q))
    p = d * best
    g = 0.72 if d.z > 0.2 else 0.0
    return p, u, g, 0.5, 0.3 + 0.7 * (1 - u)


yuzey(buhar_fn, 18, 24).kur("buhar")


def kabuk_fn(u, v):
    a = (v - 0.5) * 1.0
    b = (u - 0.5) * 1.1
    p = Vector((math.sin(a) * 1.1, math.cos(a) * 1.1 - 1.1 + 0.15 * math.cos(b * 2), math.sin(b) * 0.9))
    n = Vector((math.sin(a), math.cos(a), 0)).normalized()
    kenar = max(abs(u - 0.5), abs(v - 0.5)) * 2
    return p, n, 0.5, (0.72 if kenar > 0.75 else 0.0), 0.5, 1.0 - 0.6 * kenar


kalin(kabuk_fn, 6, 6, lambda u, v: 0.12).kur("kabuk")


def gol_fn(u, v):
    a = v * math.tau
    R = 1.6 * (1.0 + 0.15 * math.sin(a * 4 + 1.0) + 0.1 * noise.noise(Vector((math.cos(a), math.sin(a), 2.0)) * 2))
    h = 0.08 * (1 - u * u) + 0.05 * math.exp(-((u - 0.85) / 0.08) ** 2)
    if u > 0.97:
        h = -0.02
    g = 0.66 if 0.78 < u < 0.92 else 0.0
    return Vector((math.cos(a) * R * u, math.sin(a) * R * u, h)), u, g, 0.5, 1.0 - 0.7 * u


yuzey(gol_fn, 10, 40, kutup=False).kur("gol")

disa_aktar(ID)

if onizle_mi():
    # önizleme: parçaları gövdeye kur (oyundaki eklem noktaları: omuz ±0.95 / 2.55, kalça ±0.38 / 1.3)
    for ad, konum, olc in (("kol", (0.95, 0.0, 2.6), (1, 1, 1)), ("bacak", (0.38, 0.0, 1.3), (1, 1, 1))):
        ob = bpy.data.objects[ad]
        ob.location = konum
        k2 = ob.copy(); k2.data = ob.data; bpy.context.scene.collection.objects.link(k2)
        k2.location = (-konum[0], konum[1], konum[2]); k2.scale = (-1, 1, 1)
    onizle(ID, "K", yerlesim={"buhar": (1.3, 0.2, 2.9), "kabuk": (3.0, 0, 1.5), "gol": (-3.0, 0, 0)}, acilar=dort((0, 0, 1.7), 9, 6.5))
