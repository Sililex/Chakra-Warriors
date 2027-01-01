# Raiton: Shichū Shibari v2 (Raiton rehberi kart 057, palet G): dört katı sütun arasında çalışan elektrik perdesi.
# Sütun (kaya_sutun, 5 m görünür + 0.6 m gömülü): üç üst üste oyma taş blok (kare kesit, pahlı köşeler; her yüz kendi köşeleriyle →
# temiz geniş düz yüzler), tepede elektrot çıkıntısı. Gömülü taban koyu, pahlar ışık alır. Damar: iki yüzde aşağı inen kırık şimşek.
# Perde: iki sütun arası gerçek boy (3·√2 = 4.24 m, +Y): tepeleri bağlayan hat + aşağı yayılan dikey / çapraz bağlantılar (R üstte 0).
# Tepe: elektrot üstünde kısa yıldız. Çıkış: godot/data/fx_four_pillar_bind.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(57)
UP = Vector((0, 0, 1))
ARA = 3.0 * math.sqrt(2.0)
TEPE = 5.0


def blok(y, z0, z1, w0, w1, pah, kay=(0, 0), b=0.5):
    """Pahlı kare blok: her yüz ayrı köşeli (düz yüz, keskin kenar). z0 alt, z1 üst, w yarı genişlik, pah köşe kesimi"""
    def kesit(w, z):
        # gerçek pah: köşeden iki komşu kenar yönünde 'pah' kadar içeri
        out = []
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            c = Vector((math.cos(a) * w * math.sqrt(2), math.sin(a) * w * math.sqrt(2), z))
            e1 = Vector((-math.copysign(1, c.x), 0, 0)); e2 = Vector((0, -math.copysign(1, c.y), 0))
            p1 = c + e1 * pah; p2 = c + e2 * pah
            # saat yönü tersi sırası
            out += [p2, p1] if (c.x > 0) == (c.y > 0) else [p1, p2]
        return [p + Vector((kay[0], kay[1], 0)) for p in out]
    alt, ust = kesit(w0, z0), kesit(w1, z1)
    n = len(alt)
    for i in range(n):
        j = (i + 1) % n
        pah_yuz = (i % 2 == 0)   # köşe pahı (ince yüz) / geniş yüz sırası
        g = 1.0 if pah_yuz else 0.3
        rr = lambda z: 0.08 if z < 0.05 else 1.0
        q = [y.nokta(alt[i], rr(z0), g, b, (0, 0)), y.nokta(alt[j], rr(z0), g, b, (1, 0)),
             y.nokta(ust[j], rr(z1), g, b, (1, 1)), y.nokta(ust[i], rr(z1), g, b, (0, 1))]
        y.F.append(tuple(q))
    for ring, z, ters in ((ust, z1, False), (alt, z0, True)):
        ids = [y.nokta(p, 0.08 if z < 0.05 else 1.0, 1.0 if not ters else 0.3, b, (0.5, 0.5)) for p in ring]
        f = tuple(ids) if not ters else tuple(reversed(ids))
        y.F.append(f)


st = Y()
blok(st, -0.6, 1.7, 0.42, 0.40, 0.09, (0.0, 0.0))
blok(st, 1.7, 1.86, 0.46, 0.46, 0.06, (0.0, 0.0))          # ara bilezik
blok(st, 1.86, 3.5, 0.38, 0.35, 0.08, (0.03, -0.02))
blok(st, 3.5, 3.64, 0.42, 0.42, 0.05, (0.03, -0.02))
blok(st, 3.64, 4.55, 0.33, 0.27, 0.07, (0.0, 0.03))
blok(st, 4.55, 4.75, 0.2, 0.06, 0.03, (0.0, 0.03))           # tepe başlığı
blok(st, 4.75, 5.05, 0.05, 0.015, 0.01, (0.0, 0.03))         # elektrot
st.kur("kaya_sutun")
# yüz yönü denetimi: dış yüzler dışa bakmalı
ob = bpy.data.objects["kaya_sutun"]
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data)
ters = sum(1 for f in bm.faces if f.normal.dot(f.calc_center_median() - Vector((0, 0, f.calc_center_median().z))) < -1e-4 and abs(f.normal.z) < 0.5)
print("UCGEN ters yan yüz:", ters)
bm.free()

dm = Y()
for k, a in enumerate((math.pi * 0.0, math.pi)):
    x, yy = math.cos(a) * 0.41, math.sin(a) * 0.41
    yol = md_yol(Vector((x, yy, 4.5)), Vector((x * 0.95, yy * 0.95, 1.2)), 4, 0.06, dik=Vector((math.cos(a), math.sin(a), 0)))
    dm.ekle(serit(yol, lambda u: 0.022 * (1 - 0.5 * u), 0.45, k * 0.5, 0.0, 1.0, kat=1, ref=Vector((math.cos(a), math.sin(a), 0))))
dm.kur("sert_damar", True)

tp = Y()
for j in range(6):
    b = j / 6 * math.tau
    uc = Vector((math.cos(b) * 0.35, math.sin(b) * 0.35, 5.05 + random.uniform(-0.1, 0.35)))
    tp.ekle(serit(md_yol(Vector((0, 0, 5.05)), uc, 2, 0.3), lambda u: 0.02 * (1 - 0.7 * u), 0.55, j / 6, 0.0, 1.0))
tp.kur("sert_tepe", True)

# perde: tepe hattı (z 5.05) + aşağı yayılan bağlantılar; R = (5.05 - z) / 5 (üstten aşağı açılır)
pr = Y()
def rz(p):
    return max(0.0, min(1.0, (5.05 - p.z) / 5.0))
ust = md_yol(Vector((0, 0, 5.05)), Vector((0, ARA, 5.05)), 4, 0.07)
pr.ekle(serit(ust, lambda u: 0.05, 1.0, 0.1, 0.0, 0.0))
for k, f in enumerate((0.22, 0.5, 0.78)):
    j = int(f * (len(ust) - 1))
    p0 = ust[j]
    p1 = Vector((random.uniform(-0.15, 0.15), ARA * f + random.uniform(-0.3, 0.3), 0.35))
    yol = md_yol(p0, p1, 4, 0.1)
    yy = serit(yol, lambda u: 0.035 * (1 - 0.4 * u), 0.6, random.random(), 0.0, 1.0)
    yy.R = [rz(v) for v in yy.V]
    pr.ekle(yy)
for s in (0, 1):   # sütun gövdesinden çapraz iniş
    p0 = Vector((0, 0.3 if s == 0 else ARA - 0.3, 3.6))
    p1 = Vector((0, ARA * (0.62 if s == 0 else 0.38), 1.2))
    yy = serit(md_yol(p0, p1, 3, 0.14), lambda u: 0.02 * (1 - 0.5 * u), 0.3, random.random(), 0.0, 1.0)
    yy.R = [rz(v) for v in yy.V]
    pr.ekle(yy)
pr.kur("sert_perde", True)

# hedefte içe kıvrılan yaylar
ih = Y()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0 + i * 0.45) * (0.45 - i * 0.04), math.sin(a0 + i * 0.45) * (0.45 - i * 0.04), 0.4 + i * 0.13)) for i in range(8)]
    ih.ekle(serit(pts, lambda u: 0.016 * math.sin(math.pi * u) + 0.004, 0.45, random.random(), 0.0, 1.0))
ih.kur("sert_isabet", True)

disa_aktar("four_pillar_bind")
if "--onizle" in sys.argv:
    onizle2("four_pillar_bind", "G", yerlesim={"sert_isabet": (0, 2.1, 0)},
            acilar=[("yan", (9, 2.1, 2.8), (0, 2.1, 2.6), 7.5), ("capraz", (5, -4, 4), (0, 1.5, 2.5), 7.0)],
            govdeler={"kaya_sutun": ["B8C0C8", "6D7580", "2E333C"]})
