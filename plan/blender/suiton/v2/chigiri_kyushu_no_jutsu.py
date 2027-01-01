# Chigiri Kyūshū no Jutsu v2 (Suiton rehberi kart 036, palet R): Samehada kaynaklı koyu kırmızı emiş sisi.
# kan: avuçtan kılıca sürülen kısa kızıl damar (kök 0,0,0; +Z boyunca 1.2 m). sis_ic / sis_dis: alçak katlı, aralıklı opak sis
# kümeleri (yarıçap 1; Godot'ta 12 m'ye ölçeklenir; merkez ve dış çeper ayrı döner). damar: kılıçtan göğe çatallanan kızıl damarlar.
# ip: yaralıdan yapana akan ince kan akıntısı parçası (+Y boyunca 1 m, uçları açık, art arda dizilir).
# Çıkış: godot/data/fx_chigiri_kyushu_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(36)

# ---------------------------------------------------------------- kan: kılıç yüzeyinde yürüyen kısa damar
k = Y2()
pts = [Vector((0.03 * math.sin(i * 1.3), 0.02 * math.cos(i), 1.2 * i / 9)) for i in range(10)]
k.ekle(govde(pts, lambda u, a: (math.cos(a) * 0.05 * (1 - 0.6 * u), math.sin(a) * 0.025), m=8, gfn=lambda u, a: 0.0, rfn=lambda u: u))
for j in range(3):
    o = pts[3 + j * 2]
    yan = [o + Vector(((-1) ** j * 0.18 * i / 4, 0, 0.12 * i / 4)) for i in range(5)]
    k.ekle(govde(yan, lambda u, a: (math.cos(a) * 0.025 * (1 - u) + 0.004, math.sin(a) * 0.015), m=6, uc_bas=False, rfn=lambda u: u))
k.kur("kan")


# ---------------------------------------------------------------- sis kümeleri: yassı, loblu, keskin kenarlı; aralarında boşluk
def kume(c, r, h, tohum):
    """kabarık, loblu, alt yüzü yassı sis kümesi (dikey omurga, uçları yelpaze kapanır)"""
    yol = [c + Vector((0, 0, h * i / 6)) for i in range(7)]
    def kes(u, a):
        el = math.sin((0.1 + u * 0.78) * math.pi) ** 0.55 * (1.0 - 0.3 * u)
        lob = 1 + 0.25 * math.sin(a * 3 + tohum * 5 + u * 2) + 0.12 * math.sin(a * 6 + tohum)
        return (math.cos(a) * r * 1.4 * el * lob, math.sin(a) * r * el * lob)
    return govde(yol, kes, m=12, gfn=lambda u, a: 0.0, afn=lambda u: 1.0 - 0.5 * u, rfn=lambda u: 0.3, b=random.random())


for ad, n, r0, r1, z0, z1 in (("sis_ic", 7, 0.05, 0.45, 0.03, 0.12), ("sis_dis", 11, 0.55, 0.95, 0.02, 0.1)):
    s = Y2()
    for i in range(n):
        a = i / n * math.tau + random.uniform(-0.2, 0.2)
        rr = random.uniform(r0, r1)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, random.uniform(z0, z1)))
        y = kume(Vector((0, 0, 0)), random.uniform(0.09, 0.14), random.uniform(0.07, 0.12), random.random() * 9)
        y.don(don=(0, 0, math.degrees(a) + 90))
        y.don(kay=c)
        s.ekle(y)
    s.kur(ad)

# ---------------------------------------------------------------- damar: kılıçtan göğe çatallanan damarlar (kök 0,0,0, boy ~3 m)
dm = Y2()
def dal(p0, yon, boy, kal, der):
    pts = [p0]
    for i in range(1, 8):
        u = i / 7
        pts.append(pts[-1] + (yon + Vector((random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), 0))).normalized() * boy / 7)
    dm.ekle(govde(pts, lambda u, a, kal=kal: (math.cos(a) * kal * (1 - 0.8 * u) + 0.006, math.sin(a) * kal * (1 - 0.8 * u) + 0.006), m=6, uc_bas=False,
                  gfn=lambda u, a: 0.8 if u > 0.8 else 0.0, afn=lambda u: 1.0 - 0.9 * u, rfn=lambda u: u))
    if der < 2:
        for s_ in (-1, 1):
            q = pts[3 + der]
            dal(q, (yon + Vector((s_ * 0.8, random.uniform(-0.4, 0.4), 0.2))).normalized(), boy * 0.55, kal * 0.6, der + 1)
dal(Vector((0, 0, 0)), Vector((0, 0, 1)), 3.0, 0.07, 0)
dm.kur("damar")

# ---------------------------------------------------------------- ip: kan akıntısı parçası (damla boncuklu ince tüp)
yol = [Vector((0, -0.55 + 1.1 * i / 9, 0)) for i in range(10)]
izgara(lambda u, v: (yol[0].lerp(yol[-1], u) + Vector((math.cos(v * math.tau), 0, math.sin(v * math.tau))) * (0.045 + 0.025 * math.sin(u * math.tau * 2) ** 2),
                     u, 0.0, 0.9), 9, 8, kapali_v=True, b=0.5).kur("ip")

disa_aktar("chigiri_kyushu_no_jutsu", {"islak": islak_doku(128, 13.1, koyu=(0.16, 0.05, 0.07))})
if "--onizle" in sys.argv:
    onizle_su("chigiri_kyushu_no_jutsu", "R", yerlesim={"kan": (-2.5, 0, 0), "damar": (3, 0, 0), "ip": (-2.5, 0, 1.6)},
              acilar=[("capraz", (0, -3.5, 1.6), (0, 0, 0), 2.6), ("yan", (1, -12, 1.5), (1, 0, 1.4), 7.0)])
